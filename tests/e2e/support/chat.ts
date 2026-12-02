import { apiFixture, type Replies } from './app';

/** Una conversación en memoria (spec 057): la lista, el detalle, los mensajes y las acciones, como la API. */
export function chatReplies(start: { actions?: boolean } = {}): Replies {
  const chat = {
    id: 1,
    title: start.actions ? 'Música para un tutorial' : '',
    context: null,
    created_at: '2026-12-02T10:00:00Z',
    updated_at: '2026-12-02T10:00:00Z',
    messages: start.actions
      ? [
          { role: 'user', content: 'Haz música lofi de treinta segundos', at: '2026-12-02T10:00:00Z', actions: [] },
          {
            role: 'assistant',
            content: 'Te propongo esta música.',
            at: '2026-12-02T10:00:05Z',
            actions: [{ tool: 'studio_make_music', arguments: { style: ['lofi-chill'], duration_s: 30 }, status: 'proposed', job_id: null }],
          },
        ]
      : ([] as unknown[]),
  };
  let created = Boolean(start.actions);
  let turn: Record<string, unknown> | null = null;
  return ({ method, path, body }) => {
    if (method === 'GET' && path === '/llm/chats') return created ? [{ id: 1, title: chat.title, updated_at: chat.updated_at }] : [];
    if (method === 'POST' && path === '/llm/chats') {
      created = true;
      return chat;
    }
    if (method === 'GET' && path === '/llm/chats/1') return chat;
    if (method === 'POST' && path === '/llm/chats/1/messages') {
      const content = (body as { content: string }).content;
      chat.title = content;
      chat.messages.push({ role: 'user', content, at: '2026-12-02T10:01:00Z', actions: [] });
      const answer = { role: 'assistant', content: 'Para un tutorial tranquilo, prueba lofi-chill a volumen bajo.', at: '2026-12-02T10:01:05Z', actions: [] };
      turn = { id: 970, kind: 'llm.chat', status: 'done', params: { chat_id: 1 }, resource: 'cpu', progress: 1 };
      const response = { chat: { ...chat, messages: [...chat.messages] }, job: turn };
      chat.messages.push(answer);
      return response;
    }
    if (method === 'POST' && path === '/llm/chats/1/actions') {
      const action = (chat.messages[1] as { actions: Record<string, unknown>[] }).actions[0];
      Object.assign(action, { status: 'queued', job_id: 55 });
      return { chat, job: { id: 55, kind: 'music', status: 'queued', params: {}, resource: 'gpu', progress: 0 } };
    }
    if (method === 'GET' && path === '/jobs' && turn) return [...(apiFixture('jobs') as unknown[]), turn];
    return undefined;
  };
}
