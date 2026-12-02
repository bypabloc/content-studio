import { useApi } from '@/shared/api/context';
import { UIButton } from '@/shared/components/atoms/UIButton';
import { UIGrid } from '@/shared/components/atoms/UIGrid';
import { UIImage } from '@/shared/components/atoms/UIImage';
import { UIStack } from '@/shared/components/atoms/UIStack';
import { UIText } from '@/shared/components/atoms/UIText';
import { UIAlert } from '@/shared/components/molecules/UIAlert';
import { t } from '@/shared/i18n/t';

import { useMotionJob } from './useMotion';

type Still = { frame: number; path: string };

/** «Vista previa» (spec 051, D-1): encola `motion.still` con los cuadros dados y muestra los PNG al terminar. */
export function StillPreview({
  params,
  frames,
}: {
  params: Record<string, unknown> | null;
  frames: number[];
}): React.JSX.Element {
  const api = useApi();
  const { job, start, busy, error } = useMotionJob('motion.still');
  const stills = job?.status === 'done' ? ((job.result as { stills?: Still[] } | null)?.stills ?? []) : [];

  return (
    <UIStack gap="sm">
      <UIButton variant="secondary" className="self-start" disabled={params === null || busy} onClick={() => params && start({ ...params, frames })}>
        {t('motion.preview')}
      </UIButton>
      {busy ? <UIText variant="caption">{t('motion.working')}</UIText> : null}
      {error || job?.status === 'error' ? <UIAlert tone="danger">{error?.message ?? job?.error_detail ?? t('motion.job_failed')}</UIAlert> : null}
      {stills.length > 0 ? (
        <UIGrid columns={3}>
          {stills.map((still) => (
            <UIImage key={still.frame} src={api.fileUrl(still.path)} alt={t('motion.still_alt', { frame: still.frame })} className="w-full rounded-md border border-border" />
          ))}
        </UIGrid>
      ) : null}
    </UIStack>
  );
}
