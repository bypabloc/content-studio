import { cleanup, fireEvent, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';

import { ChatThread, contextLabel } from '@/features/chat/ChatThread';
import { t } from '@/shared/i18n/t';

import { api, calls, renderWith, STATUS } from '../../../assistant-harness';

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const base = { id: 1, title: 'x', context: { kind: 'text', text: 'Guion' }, created_at: 'x', updated_at: 'x' };
const user = { role: 'user', content: 'Hola', at: '1', actions: [] };
const action = { tool: 'studio_make_music', arguments: { style: ['lofi-chill'] }, status: 'proposed', job_id: null };
const reply = { role: 'assistant', content: 'Hola, ¿qué hacemos?', at: '2', actions: [action] };

describe('ChatThread (spec 057, AC-6 y AC-7)', () => {
  it('WHEN se envía con Ctrl+Enter THEN muestra el mensaje y, al terminar el turno, la respuesta', async () => {
    let answered = false;
    const fetchMock = api({
      '/llm/status': STATUS,
      '/llm/chats/1': () => ({ ...base, messages: answered ? [user, reply] : [] }),
      'POST /llm/chats/1/messages': () => {
        answered = true;
        return { chat: { ...base, messages: [user] }, job: { id: 7, kind: 'llm.chat', status: 'queued' } };
      },
      '/jobs': [{ id: 7, kind: 'llm.chat', status: 'done' }],
      '/llm/chats': [],
      'POST /llm/chats/1/actions': { chat: { ...base, messages: [user, { ...reply, actions: [{ ...action, status: 'queued', job_id: 9 }] }] }, job: { id: 9 } },
    });
    renderWith(<ChatThread chatId={1} />, fetchMock);

    expect(await screen.findByText(t('chat.context.text'))).toBeTruthy();
    const box = screen.getByRole('textbox', { name: t('chat.message') });
    fireEvent.change(box, { target: { value: 'Hola' } });
    fireEvent.keyDown(box, { key: 'Enter', ctrlKey: true });

    expect(await screen.findByText('Hola, ¿qué hacemos?')).toBeTruthy();
    expect(screen.getByText(t('chat.tool.studio_make_music'))).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: t('chat.action.run') }));
    expect(await screen.findByText(t('chat.action.queued', { id: 9 }))).toBeTruthy();
    expect(calls(fetchMock)).toContain('POST /llm/chats/1/actions');
  });

  it('un turno con error muestra su código', async () => {
    const fetchMock = api({
      '/llm/status': STATUS,
      '/llm/chats/1': { ...base, context: null, messages: [] },
      'POST /llm/chats/1/messages': { chat: { ...base, messages: [user] }, job: { id: 8 } },
      '/jobs': [{ id: 8, kind: 'llm.chat', status: 'error', error_code: 'llm_quota_exceeded' }],
      '/llm/chats': [],
    });
    renderWith(<ChatThread chatId={1} />, fetchMock);

    fireEvent.change(await screen.findByRole('textbox', { name: t('chat.message') }), { target: { value: 'Hola' } });
    fireEvent.click(screen.getByRole('button', { name: t('chat.send') }));

    await waitFor(() => expect(screen.getByText(t('error.llm_quota_exceeded'))).toBeTruthy());
  });

  it('contextLabel nombra el ítem', () => {
    expect(contextLabel({ kind: 'item', item_id: 5 })).toBe(t('chat.context.item', { id: '5' }));
    expect(contextLabel(null)).toBeNull();
  });
});
