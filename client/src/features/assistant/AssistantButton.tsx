import { UIButton } from '@/shared/components/atoms/UIButton';
import { UILink } from '@/shared/components/atoms/UILink';
import { UIStack } from '@/shared/components/atoms/UIStack';
import { UIText } from '@/shared/components/atoms/UIText';
import { useSetting } from '@/shared/hooks/useSetting';
import { type MessageKey, t } from '@/shared/i18n/t';

import { providerName } from './ProviderTasks';
import { assistantReady, LOCAL, providerReady, type TaskGroup, useAssistantStatus, useProviders } from './useAssistant';

interface Props {
  label: string;
  busy: boolean;
  error: string | null;
  disabled?: boolean;
  /** El grupo de la tarea (spec 043, D-4): decide qué proveedor tiene que estar listo. Sin grupo, el modelo local. */
  group?: TaskGroup;
  onClick: () => void;
}

/**
 * Un botón de IA (spec 021, D-5). Con el asistente apagado en Ajustes no aparece; sin el modelo instalado lleva a
 * Motores; mientras el trabajo carga el modelo y responde, dice «Cargando el asistente…». El error va debajo. Si el
 * grupo de la tarea usa un proveedor de suscripción sin programa o sin sesión, lleva a Ajustes (spec 043, D-4).
 */
export function AssistantButton({ label, busy, error, disabled = false, group, onClick }: Props): React.JSX.Element | null {
  const status = useAssistantStatus();
  const [chosen] = useSetting<string>(group ? `llm.provider.${group}` : 'llm.provider.none', LOCAL);
  const provider = group ? chosen : LOCAL;
  const providers = useProviders(provider !== LOCAL);
  if (!status.data?.enabled) return null;
  if (provider !== LOCAL) {
    const found = providers.data?.find((item) => item.id === provider);
    if (providers.data && !providerReady(found)) {
      const name = providerName(provider);
      return (
        <UILink variant="secondary" icon="bot" href="#/settings">
          {found?.installed ? t('llm.provider.login_needed', { provider: name }) : t('llm.provider.not_installed', { provider: name })}
        </UILink>
      );
    }
  } else if (!assistantReady(status.data)) {
    return (
      <UILink variant="secondary" icon="bot" href="#/engines?engine=llama-cpp">
        {t('llm.install')}
      </UILink>
    );
  }
  return (
    <UIStack gap="sm">
      <UIButton variant="secondary" icon="bot" disabled={busy || disabled} onClick={onClick}>
        {busy ? t('llm.loading') : label}
      </UIButton>
      {error ? <UIText variant="caption">{t(`error.${error}` as MessageKey)}</UIText> : null}
    </UIStack>
  );
}
