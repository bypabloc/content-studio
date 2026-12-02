import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { openUrl } from '@tauri-apps/plugin-opener';

import { useApi } from '@/shared/api/context';
import type { components } from '@/shared/api/schema';
import { UIBadge } from '@/shared/components/atoms/UIBadge';
import { UIButton } from '@/shared/components/atoms/UIButton';
import { UIStack } from '@/shared/components/atoms/UIStack';
import { UIText } from '@/shared/components/atoms/UIText';
import { UIIconButton } from '@/shared/components/molecules/UIIconButton';
import { t } from '@/shared/i18n/t';

type Account = components['schemas']['ChatgptAccount'];
type LoginStarted = components['schemas']['LoginStarted'];

/**
 * Las cuentas de ChatGPT (spec 058, AC-5): la activa la usan todas las tareas; las guardadas se activan o se quitan, y
 * «Agregar otra cuenta» abre el login sin tocar la activa (que queda guardada al terminar).
 */
export function ChatgptAccounts(): React.JSX.Element {
  const api = useApi();
  const queryClient = useQueryClient();
  const accounts = useQuery({
    queryKey: ['llm', 'chatgpt', 'accounts'],
    queryFn: () => api.get<Account[]>('/llm/chatgpt/accounts'),
    select: (found: unknown) => (Array.isArray(found) ? (found as Account[]) : []),
  });
  const refresh = (found?: Account[]) => {
    if (found) queryClient.setQueryData(['llm', 'chatgpt', 'accounts'], found);
    void queryClient.invalidateQueries({ queryKey: ['llm', 'chatgpt'] });
    void queryClient.invalidateQueries({ queryKey: ['llm', 'providers'] });
  };
  const activate = useMutation({
    mutationFn: (subject: string) => api.post<Account[]>(`/llm/chatgpt/accounts/${encodeURIComponent(subject)}/activate`),
    onSuccess: refresh,
  });
  const forget = useMutation({
    mutationFn: (subject: string) => api.del<Account[]>(`/llm/chatgpt/accounts/${encodeURIComponent(subject)}`),
    onSuccess: refresh,
  });
  const add = useMutation({
    mutationFn: () => api.post<LoginStarted>('/llm/chatgpt/login?new_account=true'),
    onSuccess: (started) => {
      void openUrl(started.auth_url).catch(() => undefined);
      refresh();
    },
  });
  return (
    <UIStack gap="sm" role="group" aria-label={t('llm.chatgpt.accounts')}>
      <UIText variant="caption">{t('llm.chatgpt.accounts')}</UIText>
      {(accounts.data ?? []).map((account) => {
        const name = account.email ?? account.subject;
        return (
          <UIStack key={account.subject} direction="row" gap="sm" align="center" className="flex-wrap">
            <UIText>{name}</UIText>
            {account.active ? (
              <UIBadge tone="accent">{t('llm.chatgpt.active')}</UIBadge>
            ) : (
              <>
                <UIButton variant="secondary" onClick={() => activate.mutate(account.subject)}>
                  {t('llm.chatgpt.use_account', { email: name })}
                </UIButton>
                <UIIconButton icon="remove" label={t('llm.chatgpt.forget', { email: name })} onClick={() => forget.mutate(account.subject)} />
              </>
            )}
          </UIStack>
        );
      })}
      <UIButton variant="secondary" icon="user-plus" className="self-start" disabled={add.isPending} onClick={() => add.mutate()}>
        {t('llm.chatgpt.add_account')}
      </UIButton>
    </UIStack>
  );
}
