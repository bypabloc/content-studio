import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { LexiconSettings } from '@/features/settings/LexiconSettings';
import { t } from '@/shared/i18n/t';

const { api } = vi.hoisted(() => ({ api: { get: vi.fn(), put: vi.fn() } }));
vi.mock('@/shared/api/context', () => ({ useApi: () => api }));

beforeEach(() => {
  api.get.mockResolvedValue({ key: 'narration.lexicon', value: { Kubernetes: 'cubernetis' } });
  api.put.mockImplementation(async (_path: string, body: { value: unknown }) => ({ key: 'narration.lexicon', ...body }));
});

afterEach(() => {
  cleanup();
  vi.clearAllMocks();
});

function renderLexicon(): void {
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <LexiconSettings />
    </QueryClientProvider>,
  );
}

describe('LexiconSettings (spec 054, AC-5)', () => {
  it('muestra cada palabra con su lectura', async () => {
    renderLexicon();

    expect(await screen.findByText(t('settings.lexicon.entry', { word: 'Kubernetes', reading: 'cubernetis' }))).toBeTruthy();
  });

  it('agregar una palabra guarda el léxico con el par nuevo', async () => {
    renderLexicon();
    await screen.findByText(t('settings.lexicon.entry', { word: 'Kubernetes', reading: 'cubernetis' }));
    const add = screen.getByRole('button', { name: t('settings.lexicon.add') }) as HTMLButtonElement;
    expect(add.disabled).toBe(true);

    fireEvent.change(screen.getByRole('textbox', { name: t('settings.lexicon.word') }), { target: { value: ' SQL ' } });
    fireEvent.change(screen.getByRole('textbox', { name: t('settings.lexicon.reading') }), { target: { value: 'ese cu ele' } });
    fireEvent.click(add);

    await waitFor(() =>
      expect(api.put).toHaveBeenCalledWith('/settings/narration.lexicon', { value: { Kubernetes: 'cubernetis', SQL: 'ese cu ele' } }),
    );
  });

  it('quitar una palabra la saca del léxico', async () => {
    renderLexicon();

    fireEvent.click(await screen.findByRole('button', { name: t('settings.lexicon.remove', { word: 'Kubernetes' }) }));

    await waitFor(() => expect(api.put).toHaveBeenCalledWith('/settings/narration.lexicon', { value: {} }));
    expect(await screen.findByText(t('settings.lexicon.empty'))).toBeTruthy();
  });
});
