import { cleanup, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, describe, expect, it, vi } from 'vitest';

import { ProviderTasks, providerName } from '@/features/assistant/ProviderTasks';
import { t } from '@/shared/i18n/t';

import { api, renderWith } from '../../../assistant-harness';

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const providers = [
  { id: 'local', installed: true, logged_in: null, plan: null, models: [], personal_use_only: false, experimental: false },
  { id: 'claude', installed: true, logged_in: true, plan: 'max', models: [], personal_use_only: false, experimental: false },
  { id: 'agy', installed: false, logged_in: null, plan: null, models: [], personal_use_only: false, experimental: false },
];

describe('ProviderTasks (spec 043, D-2)', () => {
  it('AC-2: un selector por grupo con el modelo local y los proveedores instalados', async () => {
    renderWith(<ProviderTasks />, api({ '/llm/providers': providers }));

    for (const group of ['script', 'music', 'subtitles', 'publish'] as const) {
      expect(await screen.findByRole('combobox', { name: t(`llm.provider.group.${group}`) })).toBeTruthy();
    }
    await userEvent.click(screen.getByRole('combobox', { name: t('llm.provider.group.music') }));
    expect(await screen.findByRole('option', { name: t('llm.provider.name.claude') })).toBeTruthy();
    expect(screen.queryByRole('option', { name: t('llm.provider.name.agy') })).toBeNull();
  });

  it('providerName da el nombre visible y, para un id desconocido, el id', () => {
    expect(providerName('codex')).toBe(t('llm.provider.name.codex'));
    expect(providerName('nuevo')).toBe('nuevo');
  });
});
