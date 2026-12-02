import { cleanup, fireEvent, screen, waitFor } from '@testing-library/react';
import { openUrl } from '@tauri-apps/plugin-opener';
import { afterEach, describe, expect, it, vi } from 'vitest';

import { ChatgptAccounts } from '@/features/assistant/ChatgptAccounts';
import { t } from '@/shared/i18n/t';

import { api, calls, renderWith } from '../../../assistant-harness';

vi.mock('@tauri-apps/plugin-opener', () => ({ openUrl: vi.fn(async () => undefined) }));

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  vi.mocked(openUrl).mockClear();
});

const active = { subject: 'a', email: 'a@example.com', plan: null, state: 'signed_in', active: true };
const other = { subject: 'b', email: 'b@example.com', plan: null, state: 'signed_in', active: false };

describe('ChatgptAccounts (spec 058, AC-5)', () => {
  it('activa una guardada, quita otra y agrega una cuenta nueva sin reusar la activa', async () => {
    let listed = [active, other];
    const fetchMock = api({
      '/llm/chatgpt/accounts': () => listed,
      'POST /llm/chatgpt/accounts/b/activate': () => (listed = [{ ...other, active: true }, { ...active, active: false }]),
      'DELETE /llm/chatgpt/accounts/a': () => (listed = [{ ...other, active: true }]),
      'POST /llm/chatgpt/login?new_account=true': { auth_url: 'https://auth.example/new' },
    });
    renderWith(<ChatgptAccounts />, fetchMock);

    expect(await screen.findByText(t('llm.chatgpt.active'))).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: t('llm.chatgpt.use_account', { email: 'b@example.com' }) }));
    fireEvent.click(await screen.findByRole('button', { name: t('llm.chatgpt.forget', { email: 'a@example.com' }) }));
    fireEvent.click(screen.getByRole('button', { name: t('llm.chatgpt.add_account') }));

    await waitFor(() => expect(openUrl).toHaveBeenCalledWith('https://auth.example/new'));
    expect(calls(fetchMock)).toEqual(expect.arrayContaining(['POST /llm/chatgpt/accounts/b/activate', 'DELETE /llm/chatgpt/accounts/a']));
  });
});
