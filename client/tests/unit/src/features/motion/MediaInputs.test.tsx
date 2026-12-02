import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { cleanup, render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { open } from '@tauri-apps/plugin-dialog';

import { MediaInputs } from '@/features/motion/MediaInputs';
import { t } from '@/shared/i18n/t';

const { api } = vi.hoisted(() => ({
  api: { get: vi.fn(), put: vi.fn(), post: vi.fn(), del: vi.fn(), fileUrl: (path: string) => `file://${path}` },
}));
vi.mock('@/shared/api/context', () => ({ useApi: () => api }));
vi.mock('@tauri-apps/plugin-dialog', () => ({ open: vi.fn() }));

const wrap = (node: React.ReactNode) =>
  render(<QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>{node}</QueryClientProvider>);

afterEach(() => {
  cleanup();
  vi.clearAllMocks();
});

describe('MediaInputs (spec 051, AC-5)', () => {
  it('WHEN a transcription is picked from history THEN its words.json is the words input', async () => {
    api.get.mockImplementation(async (path: string) => {
      if (path === '/jobs?status=done') return [{ id: 4, kind: 'transcribe', status: 'done', starred: false, params: {}, output_dir: 'out/t/4' }];
      if (path === '/jobs/4/outputs') return ['out/t/4/words.srt', 'out/t/4/words.json'];
      return [];
    });
    const onChange = vi.fn();
    const user = userEvent.setup();
    wrap(<MediaInputs value={{ narration: 'C:/voz.wav' }} onChange={onChange} />);

    expect(screen.getByText('C:/voz.wav')).toBeTruthy();
    const pickers = await screen.findAllByRole('combobox', { name: t('motion.media.history') });
    await user.click(pickers[1]);
    await user.click(await screen.findByRole('option', { name: /transcribe #4/ }));

    await waitFor(() => expect(onChange).toHaveBeenCalledWith({ narration: 'C:/voz.wav', words: 'out/t/4/words.json' }));
  });

  it('WHEN a file is chosen THEN it fills that input only; a cancelled dialog changes nothing', async () => {
    api.get.mockResolvedValue([]);
    vi.mocked(open).mockResolvedValueOnce('C:/musica.wav').mockResolvedValueOnce(null);
    const onChange = vi.fn();
    const user = userEvent.setup();
    wrap(<MediaInputs value={{}} onChange={onChange} />);

    const buttons = screen.getAllByRole('button', { name: t('motion.media.file') });
    await user.click(buttons[2]);
    await waitFor(() => expect(onChange).toHaveBeenCalledWith({ music: 'C:/musica.wav' }));
    await user.click(buttons[0]);

    expect(onChange).toHaveBeenCalledTimes(1);
  });
});
