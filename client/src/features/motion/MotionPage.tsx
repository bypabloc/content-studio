import { useCallback, useState } from 'react';

import { useApi } from '@/shared/api/context';
import { UIButton } from '@/shared/components/atoms/UIButton';
import { UIMedia } from '@/shared/components/atoms/UIMedia';
import { UISkeleton } from '@/shared/components/atoms/UISkeleton';
import { UIStack } from '@/shared/components/atoms/UIStack';
import { UIStatus } from '@/shared/components/atoms/UIStatus';
import { UIText } from '@/shared/components/atoms/UIText';
import { UIAlert } from '@/shared/components/molecules/UIAlert';
import { UIEmpty } from '@/shared/components/molecules/UIEmpty';
import { UISelect } from '@/shared/components/molecules/UISelect';
import { t } from '@/shared/i18n/t';

import { type Media, MediaInputs } from './MediaInputs';
import { MotionFill } from './MotionFill';
import { PropsForm } from './PropsForm';
import { type FormValues, fromProps, initialValues, schemaFields, toProps } from './schemaFields';
import { StillPreview } from './StillPreview';
import { type Composition, stillFrames, useCompositions, useMotionJob } from './useMotion';

/** Los nombres de cada formato, escritos enteros para que la etapa i18n los vea como usados. */
function formatLabel(format: string): string {
  const labels: Record<string, string> = {
    '16x9': t('motion.format.16x9'),
    '9x16': t('motion.format.9x16'),
    '4x5': t('motion.format.4x5'),
    '1x1': t('motion.format.1x1'),
  };
  return labels[format] ?? format;
}

/** El formulario de una composición: formato, props desde su esquema, medios, vista previa y render. */
function CompositionForm({ composition }: { composition: Composition }): React.JSX.Element {
  const api = useApi();
  const fields = schemaFields(composition.props);
  const [format, setFormat] = useState(composition.formats[0] ?? '9x16');
  const [values, setValues] = useState<FormValues>(() => initialValues(fields));
  const [media, setMedia] = useState<Media>({});
  const render = useMotionJob('motion.render');
  const fill = useCallback(
    (proposed: Record<string, unknown>) => setValues((current) => ({ ...current, ...fromProps(schemaFields(composition.props), proposed) })),
    [composition.props],
  );

  const { props, invalid } = toProps(fields, values);
  const needsMedia = composition.requires.length > 0;
  const mediaReady = composition.requires.every((key) => Boolean(media[key as keyof Media]));
  const params = invalid.length === 0 && mediaReady ? { composition: composition.id, format, props, ...(needsMedia ? media : {}) } : null;
  const video = render.job?.status === 'done' ? (render.job.result as { path?: string } | null)?.path : undefined;

  return (
    <UIStack gap="lg">
      <UISelect
        label={t('motion.format')}
        value={format}
        options={composition.formats.map((value) => ({ value, label: formatLabel(value) }))}
        onChange={setFormat}
      />
      <MotionFill composition={composition.id} onFill={fill} />
      <PropsForm fields={fields} values={values} onChange={(name, value) => setValues((current) => ({ ...current, [name]: value }))} />
      {needsMedia ? <MediaInputs value={media} onChange={setMedia} /> : null}
      <StillPreview params={params} frames={stillFrames(composition)} />
      <UIButton className="self-start" disabled={params === null || render.busy} onClick={() => params && render.start(params)}>
        {t('motion.render')}
      </UIButton>
      {render.busy ? <UIText variant="caption">{t('motion.working')}</UIText> : null}
      {render.error || render.job?.status === 'error' ? (
        <UIAlert tone="danger">{render.error?.message ?? render.job?.error_detail ?? t('motion.job_failed')}</UIAlert>
      ) : null}
      {video ? <UIMedia kind="video" controls src={api.fileUrl(video)} label={composition.id} className="max-h-[60vh] w-auto rounded-md" /> : null}
    </UIStack>
  );
}

/**
 * Sección Motion (spec 051): composición, formato y props desde el esquema del catálogo; «Vista previa» encola
 * `motion.still` y «Renderizar» `motion.render`. Sin el motor, un aviso lleva a Motores.
 */
export function MotionPage(): React.JSX.Element {
  const compositions = useCompositions();
  const [selected, setSelected] = useState<string | null>(null);

  if (compositions.isPending) {
    return (
      <UIStatus label={t('motion.loading')}>
        <UISkeleton className="h-64 w-full rounded-xl" />
      </UIStatus>
    );
  }
  if (compositions.isError) {
    return (
      <UIStack gap="sm">
        <UIAlert tone="danger">{t('motion.load_error')}</UIAlert>
        <UIButton variant="secondary" className="self-start" onClick={() => void compositions.refetch()}>
          {t('action.retry')}
        </UIButton>
      </UIStack>
    );
  }
  if (!compositions.data.engine_ready) {
    return (
      <UIEmpty
        icon="motion"
        title={t('motion.engine_missing')}
        action={
          <UIButton onClick={() => { window.location.hash = '#/engines?engine=remotion'; }}>
            {t('motion.install')}
          </UIButton>
        }
      />
    );
  }

  const items = compositions.data.compositions;
  const current = items.find((item) => item.id === selected) ?? items[0];
  return (
    <UIStack gap="lg">
      <UIText variant="title">{t('motion.title')}</UIText>
      <UISelect
        label={t('motion.composition')}
        value={current?.id ?? ''}
        options={items.map((item) => ({ value: item.id, label: item.id }))}
        onChange={setSelected}
      />
      {current ? <CompositionForm key={current.id} composition={current} /> : null}
    </UIStack>
  );
}
