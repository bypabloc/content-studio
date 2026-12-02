import { UIStack } from '@/shared/components/atoms/UIStack';
import { UIText } from '@/shared/components/atoms/UIText';
import { t } from '@/shared/i18n/t';
import { getLocale } from '@/shared/i18n/locale';

import type { LlmProvider } from './useAssistant';

type Quota = NonNullable<LlmProvider['quota']>;
type Window = Quota['windows'][number];

/** El nombre de cada ventana, escrito entero para que la etapa i18n lo vea usado. */
export function windowLabel(kind: string): string {
  const labels: Record<string, string> = {
    five_hour: t('llm.quota.window.five_hour'),
    seven_day: t('llm.quota.window.seven_day'),
  };
  return labels[kind] ?? kind;
}

function when(iso: string): string {
  return new Date(iso).toLocaleString(getLocale(), { weekday: 'short', hour: '2-digit', minute: '2-digit' });
}

/** Una ventana en una línea: agotada, con su porcentaje usado o solo «disponible», y cuándo se renueva. */
export function windowText(item: Window): string {
  const name = windowLabel(item.window);
  const state =
    item.status === 'exhausted' || item.status === 'rejected'
      ? t('llm.quota.exhausted')
      : item.used_percent !== null && item.used_percent !== undefined
        ? t('llm.quota.used', { percent: Math.round(item.used_percent) })
        : t('llm.quota.available');
  const resets = item.resets_at ? t('llm.quota.resets', { when: when(item.resets_at) }) : '';
  return [`${name}: ${state}`, resets].filter(Boolean).join(' · ');
}

/** La cuota de una suscripción (spec 058, AC-3), con la hora en que se supo; nada si no se sabe. */
export function QuotaLine({ quota }: { quota: LlmProvider['quota'] }): React.JSX.Element | null {
  if (!quota?.windows.length) return null;
  return (
    <UIStack gap="xs" role="group" aria-label={t('llm.quota.title')}>
      {quota.windows.map((item) => (
        <UIText key={item.window} variant="caption">
          {windowText(item)}
        </UIText>
      ))}
      <UIText variant="caption">{t('llm.quota.updated', { when: when(quota.updated_at) })}</UIText>
    </UIStack>
  );
}
