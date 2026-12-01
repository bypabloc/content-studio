import { cleanup, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, describe, expect, it, vi } from 'vitest';

import { AssistantSettings } from '@/features/assistant/AssistantSettings';
import { t } from '@/shared/i18n/t';

import { api, calls, renderWith, STATUS } from '../../../assistant-harness';

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const settings = (body: unknown) => body;
const PROVIDERS = [
  { id: 'local', installed: true, logged_in: null, plan: null, models: ['qwen3.5-9b'], personal_use_only: false, experimental: false },
  { id: 'claude', installed: true, logged_in: true, plan: 'max', models: ['haiku', 'sonnet', 'opus'], personal_use_only: false, experimental: false },
  { id: 'codex', installed: true, logged_in: false, plan: null, models: [], personal_use_only: true, experimental: false },
  { id: 'agy', installed: false, logged_in: null, plan: null, models: [], personal_use_only: false, experimental: false },
];

describe('AssistantSettings (spec 021, D-5)', () => {
  it('WHEN se apaga el asistente y se cambia la espera THEN guarda llm.enabled y llm.idle_seconds', async () => {
    const fetchMock = api({
      '/llm/status': STATUS,
      '/settings/llm.enabled': { key: 'llm.enabled', value: null },
      '/settings/llm.idle_seconds': { key: 'llm.idle_seconds', value: null },
      '/settings/select.llm.model': { key: 'select.llm.model', value: null },
      'PUT /settings/llm.enabled': settings,
      'PUT /settings/llm.idle_seconds': settings,
    });
    renderWith(<AssistantSettings />, fetchMock);

    await userEvent.click(await screen.findByRole('checkbox', { name: t('llm.settings.enabled') }));
    await userEvent.click(screen.getByRole('combobox', { name: t('llm.settings.idle') }));
    await userEvent.click(await screen.findByRole('option', { name: t('llm.settings.idle_option', { minutes: 5 }) }));

    await waitFor(() => expect(calls(fetchMock)).toContain('PUT /settings/llm.idle_seconds'));
    const bodies = fetchMock.mock.calls.filter(([, init]) => init?.method === 'PUT').map(([, init]) => String(init?.body));
    expect(bodies).toContain('{"value":false}');
    expect(bodies).toContain('{"value":300}');
  });

  it('AC-2: elegir Claude en Subtítulos guarda llm.provider.subtitles; un proveedor no instalado no se ofrece', async () => {
    const fetchMock = api({
      '/llm/status': STATUS,
      '/llm/providers': PROVIDERS,
      'PUT /settings/llm.provider.subtitles': settings,
    });
    renderWith(<AssistantSettings />, fetchMock);

    await userEvent.click(await screen.findByRole('combobox', { name: t('llm.provider.group.subtitles') }));
    expect(screen.queryByRole('option', { name: t('llm.provider.name.agy') })).toBeNull();
    await userEvent.click(await screen.findByRole('option', { name: t('llm.provider.name.claude') }));

    await waitFor(() => expect(calls(fetchMock)).toContain('PUT /settings/llm.provider.subtitles'));
    const bodies = fetchMock.mock.calls.filter(([, init]) => init?.method === 'PUT').map(([, init]) => String(init?.body));
    expect(bodies).toContain('{"value":"claude"}');
  });

  it('spec 044, AC-7: ChatGPT con tu cuenta tiene su propia tarjeta, con Continue with ChatGPT', async () => {
    const chatgpt = { id: 'chatgpt', installed: true, logged_in: false, plan: null, models: [], personal_use_only: false, experimental: true, plan_usage: false };
    renderWith(
      <AssistantSettings />,
      api({
        '/llm/status': STATUS,
        '/llm/providers': [...PROVIDERS, chatgpt],
        '/llm/chatgpt/status': { state: 'signed_out', email: null, plan: null, plan_usage: false, error: null },
      }),
    );

    expect(await screen.findByRole('button', { name: t('llm.chatgpt.continue') })).toBeTruthy();
    expect(screen.getByText(t('llm.chatgpt.title'))).toBeTruthy();
  });
});
