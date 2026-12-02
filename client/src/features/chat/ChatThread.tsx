import { useState } from 'react';

import { AssistantButton } from '@/features/assistant/AssistantButton';
import { UICard } from '@/shared/components/atoms/UICard';
import { UIStack } from '@/shared/components/atoms/UIStack';
import { UIText } from '@/shared/components/atoms/UIText';
import { UITextarea } from '@/shared/components/molecules/UITextarea';
import { type MessageKey, t } from '@/shared/i18n/t';

import { ChatAction } from './ChatAction';
import { type Chat, useChat, useChatTurn } from './useChats';

/** De qué trata la conversación, si se abrió desde un trabajo, un archivo o con un texto. */
export function contextLabel(context: Chat['context']): string | null {
  if (!context) return null;
  if (context.kind === 'job') return t('chat.context.job', { id: String(context.job_id) });
  if (context.kind === 'item') return t('chat.context.item', { id: String(context.item_id) });
  return t('chat.context.text');
}

/** Los mensajes, «Pensando…» mientras corre el turno, el error si falló y el cuadro para escribir (Ctrl+Enter envía). */
export function ChatThread({ chatId }: { chatId: number }): React.JSX.Element {
  const chat = useChat(chatId);
  const turn = useChatTurn(chatId);
  const [draft, setDraft] = useState('');
  const submit = () => {
    if (!draft.trim() || turn.busy) return;
    turn.send(draft);
    setDraft('');
  };
  const about = contextLabel(chat.data?.context ?? null);
  return (
    <UIStack gap="md" className="min-w-0 flex-1">
      {about ? <UIText variant="caption">{about}</UIText> : null}
      <UIStack gap="sm" role="log" aria-label={t('chat.list')}>
        {(chat.data?.messages ?? []).map((message, index) => (
          <UICard key={`${index}-${message.at}`}>
            <UIStack gap="sm">
              <UIText variant="caption">{message.role === 'user' ? t('chat.you') : t('chat.assistant')}</UIText>
              <UIText variant="body" className="whitespace-pre-wrap">
                {message.content}
              </UIText>
              {(message.actions ?? []).map((action, position) => (
                <ChatAction key={`${action.tool}-${position}`} action={action} busy={turn.busy} onRun={() => turn.run(index, position)} />
              ))}
            </UIStack>
          </UICard>
        ))}
      </UIStack>
      {turn.busy ? <UIText variant="caption">{t('chat.thinking')}</UIText> : null}
      {turn.error ? <UIText variant="caption">{t(`error.${turn.error}` as MessageKey)}</UIText> : null}
      <UITextarea
        label={t('chat.message')}
        value={draft}
        maxLength={8000}
        onChange={(event) => setDraft(event.target.value)}
        onKeyDown={(event) => {
          if (event.key === 'Enter' && (event.ctrlKey || event.metaKey)) submit();
        }}
      />
      <AssistantButton group="general" label={t('chat.send')} busy={turn.busy} error={null} disabled={!draft.trim()} onClick={submit} />
    </UIStack>
  );
}
