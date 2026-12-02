import { cleanup, fireEvent, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';

import { ChatPage } from '@/features/chat/ChatPage';
import { t } from '@/shared/i18n/t';

import { api, calls, renderWith, STATUS } from '../../../assistant-harness';

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
  window.location.hash = '';
});

const chat = { id: 2, title: 'Música', context: null, messages: [], created_at: 'x', updated_at: 'x' };

describe('ChatPage (spec 057, AC-6)', () => {
  it('sin conversaciones invita a crear una; crear la abre', async () => {
    const fetchMock = api({ '/llm/status': STATUS, '/llm/chats': [], 'POST /llm/chats': chat, '/llm/chats/2': chat });
    renderWith(<ChatPage />, fetchMock);

    expect(await screen.findByText(t('chat.empty'))).toBeTruthy();
    fireEvent.click(screen.getAllByRole('button', { name: t('chat.new') })[0]);

    await waitFor(() => expect(calls(fetchMock)).toContain('POST /llm/chats'));
  });

  it('abre la del hash, cambia de conversación y borra con confirmación', async () => {
    window.location.hash = '#/assistant?chat=3';
    vi.spyOn(window, 'confirm').mockReturnValue(true);
    const list = [
      { id: 2, title: 'Música', updated_at: 'x' },
      { id: 3, title: '', updated_at: 'x' },
    ];
    const fetchMock = api({
      '/llm/status': STATUS,
      '/llm/chats': list,
      '/llm/chats/2': chat,
      '/llm/chats/3': { ...chat, id: 3, title: '', context: { kind: 'job', job_id: 4 } },
      'DELETE /llm/chats/2': {},
    });
    renderWith(<ChatPage />, fetchMock);

    expect(await screen.findByText(t('chat.context.job', { id: '4' }))).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: 'Música' }));
    await waitFor(() => expect(calls(fetchMock)).toContain('GET /llm/chats/2'));
    fireEvent.click(screen.getByRole('button', { name: t('chat.delete', { title: 'Música' }) }));
    await waitFor(() => expect(calls(fetchMock)).toContain('DELETE /llm/chats/2'));
  });

  it('con el asistente apagado muestra el aviso', async () => {
    renderWith(<ChatPage />, api({ '/llm/status': { ...STATUS, enabled: false }, '/llm/chats': [] }));
    expect(await screen.findByText(t('chat.disabled'))).toBeTruthy();
  });
});
