import { renderHook, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';

import { useChatAdmin, useChatList } from '@/features/chat/useChats';

import { api, calls, wrapperFor } from '../../../assistant-harness';

afterEach(() => vi.unstubAllGlobals());

describe('useChats (spec 057)', () => {
  it('la lista ignora una respuesta que no es una lista; crear manda el contexto', async () => {
    const fetchMock = api({ '/llm/chats': { not: 'a list' }, 'POST /llm/chats': { id: 1 } });
    const wrapper = wrapperFor(fetchMock);
    const list = renderHook(() => useChatList(), { wrapper });
    await waitFor(() => expect(list.result.current.data).toEqual([]));

    const admin = renderHook(() => useChatAdmin(), { wrapper });
    admin.result.current.create.mutate({ kind: 'job', job_id: 4 });

    await waitFor(() => expect(calls(fetchMock)).toContain('POST /llm/chats'));
    const posted = fetchMock.mock.calls.find(([, init]) => (init as RequestInit | undefined)?.method === 'POST');
    const init = posted ? (posted[1] as RequestInit) : undefined;
    expect(JSON.parse(String(init?.body))).toEqual({ context: { kind: 'job', job_id: 4 } });
  });
});
