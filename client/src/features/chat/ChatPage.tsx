import { useState } from 'react';

import { useAssistantStatus } from '@/features/assistant/useAssistant';
import { UIButton } from '@/shared/components/atoms/UIButton';
import { UIStack } from '@/shared/components/atoms/UIStack';
import { UIEmpty } from '@/shared/components/molecules/UIEmpty';
import { UIIconButton } from '@/shared/components/molecules/UIIconButton';
import { t } from '@/shared/i18n/t';
import { hashParams } from '@/shared/navigation/hash';

import { ChatThread } from './ChatThread';
import { useChatAdmin, useChatList } from './useChats';

/**
 * Sección Asistente (spec 057, AC-6): las conversaciones a la izquierda y la elegida a la derecha. `#/assistant?chat=<id>`
 * abre una (el diagnóstico de la cola la crea con el trabajo como contexto). Con el asistente apagado, un aviso.
 */
export function ChatPage(): React.JSX.Element {
  const status = useAssistantStatus();
  const list = useChatList();
  const { create, remove } = useChatAdmin();
  const [selected, setSelected] = useState<number | null>(() => Number(hashParams().get('chat')) || null);
  if (status.data && !status.data.enabled) return <UIEmpty icon="message-circle" title={t('chat.disabled')} />;
  const chats = list.data ?? [];
  const current = chats.some((chat) => chat.id === selected) ? selected : (chats[0]?.id ?? null);
  const start = () => create.mutate(undefined, { onSuccess: (chat) => setSelected(chat.id) });
  return (
    <UIStack direction="row" gap="lg" align="start" className="flex-wrap md:flex-nowrap">
      <UIStack gap="sm" className="w-full md:w-64" role="group" aria-label={t('chat.list')}>
        <UIButton icon="plus" onClick={start}>
          {t('chat.new')}
        </UIButton>
        {chats.map((chat) => (
          <UIStack key={chat.id} direction="row" gap="xs" align="center">
            <UIButton
              variant={chat.id === current ? 'secondary' : 'ghost'}
              aria-current={chat.id === current ? 'true' : undefined}
              className="min-w-0 flex-1 justify-start truncate"
              onClick={() => setSelected(chat.id)}
            >
              {chat.title || t('chat.untitled')}
            </UIButton>
            <UIIconButton
              icon="remove"
              label={t('chat.delete', { title: chat.title || t('chat.untitled') })}
              onClick={() => {
                if (window.confirm(t('chat.delete_confirm'))) remove.mutate(chat.id);
              }}
            />
          </UIStack>
        ))}
      </UIStack>
      {current !== null ? (
        <ChatThread key={current} chatId={current} />
      ) : (
        <UIEmpty icon="message-circle" title={t('chat.empty')} action={<UIButton onClick={start}>{t('chat.new')}</UIButton>} />
      )}
    </UIStack>
  );
}
