import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useEffect, useState } from 'react';

import { useApi } from '@/shared/api/context';
import type { components } from '@/shared/api/schema';

export type Chat = components['schemas']['Chat'];
export type ChatSummary = components['schemas']['ChatSummary'];
type ChatTurn = components['schemas']['ChatTurn'];
type Job = components['schemas']['Job'];

const FINISHED = ['done', 'error', 'cancelled'];
const LIST = ['llm', 'chats'];

/** Las conversaciones, la más reciente primero (spec 057). */
export function useChatList() {
  const api = useApi();
  return useQuery({
    queryKey: LIST,
    queryFn: () => api.get<ChatSummary[]>('/llm/chats'),
    select: (found: unknown) => (Array.isArray(found) ? (found as ChatSummary[]) : []),
  });
}

/** Una conversación con sus mensajes. */
export function useChat(chatId: number | null) {
  const api = useApi();
  return useQuery({
    queryKey: ['llm', 'chat', chatId],
    queryFn: () => api.get<Chat>(`/llm/chats/${chatId}`),
    enabled: chatId !== null,
  });
}

/** Crear (con un contexto opcional) y borrar conversaciones. */
export function useChatAdmin() {
  const api = useApi();
  const queryClient = useQueryClient();
  const refresh = () => void queryClient.invalidateQueries({ queryKey: LIST });
  const create = useMutation({
    mutationFn: (context?: Record<string, unknown>) => api.post<Chat>('/llm/chats', context ? { context } : {}),
    onSuccess: refresh,
  });
  const remove = useMutation({ mutationFn: (chatId: number) => api.del(`/llm/chats/${chatId}`), onSuccess: refresh });
  return { create, remove };
}

/**
 * Un turno: enviar encola `llm.chat` y sigue su trabajo en la caché de la cola (la actualizan los eventos); al terminar,
 * vuelve a pedir la conversación, que ya trae la respuesta. Ejecutar una acción encola su trabajo.
 */
export function useChatTurn(chatId: number | null) {
  const api = useApi();
  const queryClient = useQueryClient();
  const [pending, setPending] = useState<number | null>(null);
  const store = (turn: ChatTurn) => {
    queryClient.setQueryData(['llm', 'chat', chatId], turn.chat);
    void queryClient.invalidateQueries({ queryKey: ['jobs'] });
  };
  const send = useMutation({
    mutationFn: (content: string) => api.post<ChatTurn>(`/llm/chats/${chatId}/messages`, { content }),
    onSuccess: (turn) => {
      store(turn);
      setPending(turn.job.id);
    },
  });
  const run = useMutation({
    mutationFn: (target: { message: number; action: number }) => api.post<ChatTurn>(`/llm/chats/${chatId}/actions`, target),
    onSuccess: store,
  });
  const jobs = useQuery({ queryKey: ['jobs'], queryFn: () => api.get<Job[]>('/jobs'), enabled: pending !== null });
  const job = jobs.data?.find((item) => item.id === pending);
  const finished = job !== undefined && FINISHED.includes(job.status);
  useEffect(() => {
    if (finished) {
      void queryClient.invalidateQueries({ queryKey: ['llm', 'chat', chatId] });
      void queryClient.invalidateQueries({ queryKey: LIST });
    }
  }, [finished, chatId, queryClient]);
  return {
    send: (content: string) => send.mutate(content),
    run: (message: number, action: number) => run.mutate({ message, action }),
    busy: send.isPending || (pending !== null && !finished),
    error: job?.status === 'error' ? (job.error_code ?? 'process_failed') : send.error || run.error ? 'process_failed' : null,
  };
}
