import { UIButton } from '@/shared/components/atoms/UIButton';
import { UICard } from '@/shared/components/atoms/UICard';
import { UIFixedValue } from '@/shared/components/atoms/UIFixedValue';
import { UIStack } from '@/shared/components/atoms/UIStack';
import { UIStatusBadge } from '@/shared/components/atoms/UIStatusBadge';
import { UIText } from '@/shared/components/atoms/UIText';
import { UIAlert } from '@/shared/components/molecules/UIAlert';
import { UIIconButton } from '@/shared/components/molecules/UIIconButton';
import { UISelect } from '@/shared/components/molecules/UISelect';
import { useSetting } from '@/shared/hooks/useSetting';
import { t } from '@/shared/i18n/t';

import { providerName } from './ProviderTasks';
import { QuotaLine } from './QuotaLine';
import { type LlmProvider, useRefreshProviders } from './useAssistant';

/** El comando que inicia sesión en cada CLI (spec 043, D-5): lo corre el usuario en su terminal. */
export const LOGIN_COMMANDS: Record<string, string> = {
  claude: 'claude  →  /login', // i18n-ignore: comando del CLI
  codex: 'codex login', // i18n-ignore: comando del CLI
  agy: 'agy', // i18n-ignore: comando del CLI
};

function session(provider: LlmProvider): { status: 'delivered' | 'voided' | 'pending'; label: string } {
  if (provider.logged_in === true) return { status: 'delivered', label: t('llm.provider.logged_in') };
  if (provider.logged_in === false) return { status: 'voided', label: t('llm.provider.logged_out') };
  return { status: 'pending', label: t('llm.provider.login_unknown') };
}

/** Un proveedor de suscripción en Ajustes (spec 043, D-3): estado, plan, modelo, cómo iniciar sesión y refrescar. */
export function ProviderCard({ provider }: { provider: LlmProvider }): React.JSX.Element {
  const [model, setModel] = useSetting<string>(`llm.model.${provider.id}`, '');
  const refresh = useRefreshProviders();
  const command = LOGIN_COMMANDS[provider.id] ?? provider.id;
  const options = provider.models.map((id) => ({ value: id, label: id }));
  const state = session(provider);
  return (
    <UICard className="p-4">
      <UIStack gap="sm">
        <UIStack direction="row" gap="sm" align="center" className="flex-wrap">
          <UIText variant="subtitle">{providerName(provider.id)}</UIText>
          <UIStatusBadge
            status={provider.installed ? 'delivered' : 'voided'}
            label={provider.installed ? t('llm.provider.installed') : t('llm.provider.missing')}
          />
          {provider.installed ? <UIStatusBadge status={state.status} label={state.label} /> : null}
        </UIStack>
        {provider.plan ? <UIText variant="caption">{t('llm.provider.plan', { plan: provider.plan })}</UIText> : null}
        <QuotaLine quota={provider.quota} />
        {provider.personal_use_only ? <UIAlert tone="info">{t('llm.provider.personal_use')}</UIAlert> : null}
        {provider.installed ? (
          <UISelect
            label={t('llm.provider.model')}
            emptyOption={t('llm.provider.model_default')}
            value={model}
            options={options}
            onChange={setModel}
          />
        ) : null}
        {provider.logged_in !== true ? (
          <UIStack direction="row" gap="sm" align="end" className="flex-wrap">
            <UIFixedValue label={t('llm.provider.login_command')} value={command} />
            <UIIconButton icon="copy" label={t('llm.provider.copy')} onClick={() => void navigator.clipboard?.writeText(command)} />
          </UIStack>
        ) : null}
        <UIStack direction="row" gap="sm">
          <UIButton variant="secondary" icon="refresh-cw" disabled={refresh.isPending} onClick={() => refresh.mutate()}>
            {t('llm.provider.refresh')}
          </UIButton>
        </UIStack>
      </UIStack>
    </UICard>
  );
}
