import { UIBadge } from '@/shared/components/atoms/UIBadge';
import { UIButton } from '@/shared/components/atoms/UIButton';
import { UICard } from '@/shared/components/atoms/UICard';
import { UIStack } from '@/shared/components/atoms/UIStack';
import { UIText } from '@/shared/components/atoms/UIText';
import { t } from '@/shared/i18n/t';

import type { Chat } from './useChats';

type Action = NonNullable<Chat['messages'][number]['actions']>[number];

/** El nombre de cada herramienta, escrito entero para que la etapa i18n lo vea usado. */
export function toolLabel(tool: string): string {
  const labels: Record<string, string> = {
    studio_narrate: t('chat.tool.studio_narrate'),
    studio_make_music: t('chat.tool.studio_make_music'),
    studio_transcribe: t('chat.tool.studio_transcribe'),
    studio_clean_silences: t('chat.tool.studio_clean_silences'),
    studio_convert_media: t('chat.tool.studio_convert_media'),
    studio_render_motion: t('chat.tool.studio_render_motion'),
  };
  return labels[tool] ?? tool;
}

/** Una acción propuesta (spec 057, AC-7): qué hace, con qué argumentos, y «Ejecutar» o su trabajo en la cola. */
export function ChatAction({ action, busy, onRun }: { action: Action; busy: boolean; onRun: () => void }): React.JSX.Element {
  return (
    <UICard>
      <UIStack gap="sm" role="group" aria-label={toolLabel(action.tool)}>
        <UIText variant="subtitle">{toolLabel(action.tool)}</UIText>
        <UIText variant="caption" className="break-all">
          {JSON.stringify(action.arguments)}
        </UIText>
        {action.status === 'proposed' ? (
          <UIButton variant="secondary" icon="play" className="self-start" disabled={busy} onClick={onRun}>
            {t('chat.action.run')}
          </UIButton>
        ) : (
          <UIBadge tone="accent">{t('chat.action.queued', { id: action.job_id ?? '' })}</UIBadge>
        )}
      </UIStack>
    </UICard>
  );
}
