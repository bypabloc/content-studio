import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { openUrl } from '@tauri-apps/plugin-opener';
import { useEffect, useRef } from 'react';

import { useApi } from '@/shared/api/context';
import type { components } from '@/shared/api/schema';
import { UIButton } from '@/shared/components/atoms/UIButton';
import { UICard } from '@/shared/components/atoms/UICard';
import { UIStack } from '@/shared/components/atoms/UIStack';
import { UIStatusBadge } from '@/shared/components/atoms/UIStatusBadge';
import { UIText } from '@/shared/components/atoms/UIText';
import { UIAlert } from '@/shared/components/molecules/UIAlert';
import { t } from '@/shared/i18n/t';

import { ChatgptAccounts } from './ChatgptAccounts';
import { QuotaLine } from './QuotaLine';
import { useProviders } from './useAssistant';

type ChatgptStatus = components['schemas']['ChatgptStatus'];
type LoginStarted = components['schemas']['LoginStarted'];
const POLL_MS = 2000;

/** El estado de la cuenta de ChatGPT; mientras el login está `pending`, se pregunta cada 2 s (spec 044, AC-7). */
export function useChatgptStatus() {
  const api = useApi();
  return useQuery({
    queryKey: ['llm', 'chatgpt'],
    queryFn: () => api.get<ChatgptStatus>('/llm/chatgpt/status'),
    refetchInterval: (query) => (query.state.data?.state === 'pending' ? POLL_MS : false),
  });
}

/**
 * Ajustes > Asistente > ChatGPT con tu cuenta (spec 044, D-9): «Continue with ChatGPT» abre el navegador, el estado se
 * sondea hasta que el login termina y, con la sesión, muestra la cuenta, el plan y «Cerrar sesión». Es experimental.
 */
export function ChatgptCard(): React.JSX.Element {
  const api = useApi();
  const queryClient = useQueryClient();
  const status = useChatgptStatus();
  const providers = useProviders();
  const refresh = () => {
    void queryClient.invalidateQueries({ queryKey: ['llm', 'chatgpt'] });
    void queryClient.invalidateQueries({ queryKey: ['llm', 'providers'] });
  };
  const login = useMutation({
    mutationFn: () => api.post<LoginStarted>('/llm/chatgpt/login'),
    onSuccess: (started) => {
      void openUrl(started.auth_url).catch(() => undefined);
      refresh();
    },
  });
  const logout = useMutation({ mutationFn: () => api.del('/llm/chatgpt/login'), onSuccess: refresh });
  const state = status.data?.state ?? 'signed_out';
  const previous = useRef(state);
  useEffect(() => {
    // Al terminar el login, «Proveedor por tarea» tiene que ver la sesión nueva.
    if (previous.current === 'pending' && state !== 'pending') refresh();
    previous.current = state;
  });
  const account = status.data;
  const continueButton = (
    <UIButton icon="external-link" disabled={login.isPending} onClick={() => login.mutate()}>
      {t('llm.chatgpt.continue')}
    </UIButton>
  );
  return (
    <UICard className="p-4">
      <UIStack gap="sm">
        <UIStack direction="row" gap="sm" align="center" className="flex-wrap">
          <UIText variant="subtitle">{t('llm.chatgpt.title')}</UIText>
          <UIStatusBadge status="pending" label={t('llm.chatgpt.experimental')} />
        </UIStack>
        {account?.error && state !== 'signed_in' ? (
          <UIAlert>{t('llm.chatgpt.login_failed', { code: account.error })}</UIAlert>
        ) : null}
        {state === 'expired' ? <UIAlert>{t('llm.chatgpt.expired')}</UIAlert> : null}
        {state === 'pending' ? <UIText>{t('llm.chatgpt.pending')}</UIText> : null}
        {state === 'signed_in' ? (
          <UIText>
            {account?.plan
              ? t('llm.chatgpt.signed_in', { email: account.email ?? '', plan: account.plan })
              : t('llm.chatgpt.signed_in_no_plan', { email: account?.email ?? '' })}
          </UIText>
        ) : null}
        {state === 'signed_in' ? <ChatgptAccounts /> : null}
        {state === 'signed_in' ? <QuotaLine quota={providers.data?.find((item) => item.id === 'chatgpt')?.quota} /> : null}
        {state === 'signed_in' && !account?.plan_usage ? <UIAlert tone="info">{t('llm.chatgpt.no_plan_usage')}</UIAlert> : null}
        <UIStack direction="row" gap="sm" className="flex-wrap">
          {state !== 'pending' && (state !== 'signed_in' || !account?.plan_usage) ? continueButton : null}
          {state === 'signed_in' ? (
            <UIButton variant="secondary" icon="log-out" disabled={logout.isPending} onClick={() => logout.mutate()}>
              {t('llm.chatgpt.sign_out')}
            </UIButton>
          ) : null}
        </UIStack>
      </UIStack>
    </UICard>
  );
}
