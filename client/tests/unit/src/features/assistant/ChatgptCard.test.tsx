import { cleanup, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { openUrl } from '@tauri-apps/plugin-opener';
import { afterEach, describe, expect, it, vi } from 'vitest';

import { ChatgptCard } from '@/features/assistant/ChatgptCard';
import { ProviderTasks } from '@/features/assistant/ProviderTasks';
import { t } from '@/shared/i18n/t';

import { api, calls, renderWith } from '../../../assistant-harness';

vi.mock('@tauri-apps/plugin-opener', () => ({ openUrl: vi.fn(async () => undefined) }));

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  vi.mocked(openUrl).mockClear();
});

const signedOut = { state: 'signed_out', email: null, plan: null, plan_usage: false, error: null };
const signedIn = { state: 'signed_in', email: 'persona@example.com', plan: 'plus', plan_usage: true, error: null };

describe('ChatgptCard (spec 044, AC-7)', () => {
  it('AC-7: sin sesión, Continue with ChatGPT abre auth_url', async () => {
    const fetchMock = api({ '/llm/chatgpt/status': signedOut, 'POST /llm/chatgpt/login': { auth_url: 'https://auth.example/authorize' } });
    renderWith(<ChatgptCard />, fetchMock);

    await userEvent.click(await screen.findByRole('button', { name: t('llm.chatgpt.continue') }));

    await waitFor(() => expect(openUrl).toHaveBeenCalledWith('https://auth.example/authorize'));
    expect(screen.getByText(t('llm.chatgpt.experimental'))).toBeTruthy();
  });

  it('AC-7: pending muestra el aviso y sondea', async () => {
    let answers = 0;
    const fetchMock = api({ '/llm/chatgpt/status': () => (++answers < 2 ? { ...signedOut, state: 'pending' } : signedIn) });
    renderWith(<ChatgptCard />, fetchMock);

    expect(await screen.findByText(t('llm.chatgpt.pending'))).toBeTruthy();
    expect(screen.queryByRole('button', { name: t('llm.chatgpt.continue') })).toBeNull();
    expect(await screen.findByText(t('llm.chatgpt.signed_in', { email: 'persona@example.com', plan: 'plus' }), {}, { timeout: 4000 })).toBeTruthy();
  });

  it('AC-7: signed_in muestra la cuenta, Experimental y Cerrar sesión', async () => {
    const fetchMock = api({ '/llm/chatgpt/status': signedIn, 'DELETE /llm/chatgpt/login': signedOut });
    renderWith(<ChatgptCard />, fetchMock);

    await userEvent.click(await screen.findByRole('button', { name: t('llm.chatgpt.sign_out') }));

    await waitFor(() => expect(calls(fetchMock)).toContain('DELETE /llm/chatgpt/login'));
    expect(screen.getByText(t('llm.chatgpt.experimental'))).toBeTruthy();
  });

  it('spec 045, AC-3: sin plan muestra solo la cuenta', async () => {
    renderWith(<ChatgptCard />, api({ '/llm/chatgpt/status': { ...signedIn, plan: null } }));

    expect(await screen.findByText(t('llm.chatgpt.signed_in_no_plan', { email: 'persona@example.com' }))).toBeTruthy();
  });

  it('AC-7: sin el uso del plan avisa y ofrece volver a iniciar sesión; vencida lo dice', async () => {
    renderWith(<ChatgptCard />, api({ '/llm/chatgpt/status': { ...signedIn, plan_usage: false } }));
    expect(await screen.findByText(t('llm.chatgpt.no_plan_usage'))).toBeTruthy();
    expect(screen.getByRole('button', { name: t('llm.chatgpt.continue') })).toBeTruthy();
    cleanup();

    renderWith(<ChatgptCard />, api({ '/llm/chatgpt/status': { ...signedOut, state: 'expired' } }));
    expect(await screen.findByText(t('llm.chatgpt.expired'))).toBeTruthy();
  });

  const base = { id: 'chatgpt', installed: true, plan: 'plus', models: [], personal_use_only: false, experimental: true };
  const local = { id: 'local', installed: true, logged_in: null, plan: null, models: [], personal_use_only: false, experimental: false };

  it('AC-7: sin el uso del plan, chatgpt no se ofrece en Proveedor por tarea (queda el modelo local fijo)', async () => {
    renderWith(<ProviderTasks />, api({ '/llm/providers': [local, { ...base, logged_in: true, plan_usage: false }] }));

    expect(await screen.findByText(t('llm.provider.group.script'))).toBeTruthy();
    expect(screen.queryByRole('combobox', { name: t('llm.provider.group.script') })).toBeNull();
  });

  it('AC-7: con la sesión y el uso del plan, chatgpt se ofrece en Proveedor por tarea', async () => {
    renderWith(<ProviderTasks />, api({ '/llm/providers': [local, { ...base, logged_in: true, plan_usage: true }] }));

    await userEvent.click(await screen.findByRole('combobox', { name: t('llm.provider.group.script') }));

    expect(await screen.findByRole('option', { name: t('llm.chatgpt.title') })).toBeTruthy();
  });
});
