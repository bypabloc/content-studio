import { UIButton } from '@/shared/components/atoms/UIButton';
import { UIStack } from '@/shared/components/atoms/UIStack';
import { UIText } from '@/shared/components/atoms/UIText';
import { t } from '@/shared/i18n/t';
import type { SuggestState, SuggestedSpan } from './useTakes';

// Los segundos con un decimal, para la etiqueta del tramo.
const tenths = (value: number): string => String(Math.round(value * 10) / 10);

/**
 * «Sugerir tramos» al importar una voz (spec 047, AC-6): transcribe el archivo y lista los tramos de 8 a 12 s con habla
 * continua, con su texto; elegir uno fija el inicio y el fin del formulario.
 */
export function SuggestedSpans({
  suggest,
  state,
  spans,
  onPick,
}: {
  suggest: () => void;
  state: SuggestState;
  spans: SuggestedSpan[];
  onPick: (span: SuggestedSpan) => void;
}): React.JSX.Element {
  return (
    <UIStack gap="sm">
      <UIButton variant="secondary" icon="search" className="self-start" disabled={state === 'running'} onClick={suggest}>
        {t('voices.import.suggest')}
      </UIButton>
      {state === 'running' ? <UIText variant="caption">{t('voices.import.suggesting')}</UIText> : null}
      {state === 'error' ? <UIText variant="caption">{t('voices.import.suggest_error')}</UIText> : null}
      {state === 'done' && spans.length === 0 ? <UIText variant="caption">{t('voices.import.suggest_none')}</UIText> : null}
      {spans.length > 0 ? (
        <UIStack gap="xs">
          <UIText variant="caption">{t('voices.import.suggested')}</UIText>
          {spans.map((span) => (
            <UIStack key={span.start} direction="row" align="center" gap="sm">
              <UIButton variant="ghost" onClick={() => onPick(span)}>
                {t('voices.import.span_label', { start: tenths(span.start), end: tenths(span.end) })}
              </UIButton>
              <UIText variant="caption">{span.text}</UIText>
            </UIStack>
          ))}
        </UIStack>
      ) : null}
    </UIStack>
  );
}
