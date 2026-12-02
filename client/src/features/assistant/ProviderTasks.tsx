import { UIStack } from '@/shared/components/atoms/UIStack';
import { UIText } from '@/shared/components/atoms/UIText';
import { UISelect } from '@/shared/components/molecules/UISelect';
import { useSetting } from '@/shared/hooks/useSetting';
import { t } from '@/shared/i18n/t';

import { LOCAL, type LlmProvider, TASK_GROUPS, type TaskGroup, useProviders } from './useAssistant';

const NAMES: Record<string, () => string> = {
  local: () => t('llm.provider.name.local'),
  claude: () => t('llm.provider.name.claude'),
  codex: () => t('llm.provider.name.codex'),
  agy: () => t('llm.provider.name.agy'),
  chatgpt: () => t('llm.chatgpt.title'),
};
const GROUP_LABELS: Record<TaskGroup, () => string> = {
  script: () => t('llm.provider.group.script'),
  music: () => t('llm.provider.group.music'),
  subtitles: () => t('llm.provider.group.subtitles'),
  publish: () => t('llm.provider.group.publish'),
  general: () => t('llm.provider.group.general'),
};

/** El nombre visible de un proveedor (Modelo local, Claude, ChatGPT (Codex), Antigravity); uno nuevo, su id. */
export function providerName(id: string): string {
  return NAMES[id]?.() ?? id;
}

/** ChatGPT con tu cuenta solo se ofrece con la sesión iniciada y el uso del plan aprobado (spec 044, AC-7). */
function offerable(provider: LlmProvider): boolean {
  if (provider.id === 'chatgpt') return provider.logged_in === true && provider.plan_usage === true;
  return provider.installed;
}

function GroupSelect({ group, providers }: { group: TaskGroup; providers: LlmProvider[] }): React.JSX.Element {
  const [chosen, setChosen] = useSetting<string>(`llm.provider.${group}`, LOCAL);
  const offered = providers.filter((provider) => provider.id !== LOCAL && (offerable(provider) || provider.id === chosen));
  const options = [LOCAL, ...offered.map((provider) => provider.id)].map((id) => ({ value: id, label: providerName(id) }));
  return (
    <UISelect label={GROUP_LABELS[group]()} value={chosen} options={options} onChange={setChosen} />
  );
}

/** Ajustes > Asistente > Proveedor por tarea (spec 043, D-2): un selector por grupo, guardado en `llm.provider.<grupo>`. */
export function ProviderTasks(): React.JSX.Element {
  const providers = useProviders();
  return (
    <UIStack gap="sm">
      <UIText variant="subtitle">{t('llm.provider.title')}</UIText>
      {TASK_GROUPS.map((group) => (
        <GroupSelect key={group} group={group} providers={providers.data ?? []} />
      ))}
    </UIStack>
  );
}
