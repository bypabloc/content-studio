import { cleanup, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, describe, expect, it, vi } from 'vitest';

import { LOGIN_COMMANDS, ProviderCard } from '@/features/assistant/ProviderCard';
import { t } from '@/shared/i18n/t';

import { api, calls, renderWith } from '../../../assistant-harness';

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const claude = { id: 'claude', installed: true, logged_in: true, plan: 'max', models: ['haiku', 'sonnet'], personal_use_only: false, experimental: false };
const codex = { id: 'codex', installed: true, logged_in: false, plan: null, models: [], personal_use_only: true, experimental: false };

describe('ProviderCard (spec 043, D-3)', () => {
  it('AC-3: Claude con sesión muestra el plan y elegir haiku guarda llm.model.claude', async () => {
    const fetchMock = api({ 'PUT /settings/llm.model.claude': (body: unknown) => body });
    renderWith(<ProviderCard provider={claude} />, fetchMock);

    expect(screen.getByText(t('llm.provider.logged_in'))).toBeTruthy();
    expect(screen.getByText(t('llm.provider.plan', { plan: 'max' }))).toBeTruthy();
    expect(screen.queryByText(t('llm.provider.personal_use'))).toBeNull();
    await userEvent.click((await screen.findAllByRole('combobox'))[0]);
    await userEvent.click(await screen.findByRole('option', { name: 'haiku' }));

    await waitFor(() => expect(calls(fetchMock)).toContain('PUT /settings/llm.model.claude'));
  });

  it('AC-3: Codex sin sesión muestra el comando, Copiar y el aviso de uso personal', async () => {
    const writeText = vi.fn(async () => {});
    vi.stubGlobal('navigator', { ...navigator, clipboard: { writeText } });
    renderWith(<ProviderCard provider={codex} />, api({}));

    expect(screen.getByText(t('llm.provider.logged_out'))).toBeTruthy();
    expect(screen.getByText(t('llm.provider.personal_use'))).toBeTruthy();
    expect(screen.getByText(LOGIN_COMMANDS.codex)).toBeTruthy();
    await userEvent.click(screen.getByRole('button', { name: t('llm.provider.copy') }));
    expect(writeText).toHaveBeenCalledWith('codex login');
  });

  it('AC-3: Volver a comprobar pide el estado con refresh=true', async () => {
    const fetchMock = api({ '/llm/providers?refresh=true': [claude] });
    renderWith(<ProviderCard provider={claude} />, fetchMock);

    await userEvent.click(screen.getByRole('button', { name: t('llm.provider.refresh') }));

    await waitFor(() => expect(calls(fetchMock)).toContain('GET /llm/providers?refresh=true'));
  });
});
