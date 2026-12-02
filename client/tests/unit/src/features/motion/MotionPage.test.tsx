import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { open } from '@tauri-apps/plugin-dialog';
import { cleanup, render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import { MotionPage } from '@/features/motion/MotionPage';
import { t } from '@/shared/i18n/t';

const { api } = vi.hoisted(() => ({
  api: { get: vi.fn(), put: vi.fn(), post: vi.fn(), del: vi.fn(), fileUrl: (path: string) => `file://${path}` },
}));
vi.mock('@/shared/api/context', () => ({ useApi: () => api }));
vi.mock('@tauri-apps/plugin-dialog', () => ({ open: vi.fn() }));

const catalog = {
  id: 'violet-night-catalog',
  theme: 'violet-night',
  formats: ['9x16', '16x9'],
  requires: [],
  fps: 30,
  duration_s: 30,
  props: { type: 'object', properties: { title: { type: 'string', minLength: 1, default: 'Hola' } } },
};
const narrated = {
  ...catalog,
  id: 'violet-night-narrated',
  formats: ['9x16'],
  requires: ['narration', 'words'],
  duration_s: 10,
  props: { type: 'object', properties: { kicker: { type: 'string', default: 'Studio' } } },
};
const stills = [0, 450, 855].map((frame) => ({ frame, path: `out/motion/a-9x16-${frame}.png` }));
let compositions: () => Promise<unknown>;

beforeEach(() => {
  compositions = async () => ({ engine_ready: true, compositions: [catalog, narrated] });
  api.get.mockImplementation(async (path: string) => {
    if (path === '/motion/compositions') return compositions();
    if (path === '/jobs/7') return { id: 7, status: 'done', result: { stills } };
    if (path === '/jobs/8') return { id: 8, status: 'done', result: { path: 'out/motion/a-9x16.mp4' } };
    return [];
  });
  api.post.mockImplementation(async (_path: string, body: { kind: string }) => ({ id: body.kind === 'motion.still' ? 7 : 8, status: 'queued' }));
});

afterEach(() => {
  cleanup();
  vi.clearAllMocks();
  window.location.hash = '';
});

function renderPage() {
  return render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <MotionPage />
    </QueryClientProvider>,
  );
}

describe('MotionPage (spec 051, AC-5)', () => {
  it('WHEN the catalog is loading THEN it announces the loading state', () => {
    compositions = () => new Promise(() => undefined);
    renderPage();

    expect(screen.getByText(t('motion.loading'))).toBeTruthy();
  });

  it('WHEN the engine is missing THEN the notice button goes to Engines', async () => {
    compositions = async () => ({ engine_ready: false, compositions: [catalog] });
    const user = userEvent.setup();
    renderPage();

    expect(await screen.findByText(t('motion.engine_missing'))).toBeTruthy();
    await user.click(screen.getByRole('button', { name: t('motion.install') }));

    expect(window.location.hash).toBe('#/engines?engine=remotion');
  });

  it('WHEN the catalog fails THEN it shows the error and retry asks again', async () => {
    compositions = async () => {
      throw new Error('boom');
    };
    const user = userEvent.setup();
    renderPage();

    expect(await screen.findByText(t('motion.load_error'))).toBeTruthy();
    compositions = async () => ({ engine_ready: true, compositions: [catalog] });
    await user.click(screen.getByRole('button', { name: t('action.retry') }));

    expect(await screen.findByRole('button', { name: t('motion.preview') })).toBeTruthy();
  });

  it('WHEN preview and render are pressed THEN they queue their jobs with the form props and show the results', async () => {
    const user = userEvent.setup();
    renderPage();

    const title = await screen.findByRole('textbox', { name: /title/ });
    await user.clear(title);
    await user.type(title, 'Nuevo');
    await user.click(screen.getByRole('button', { name: t('motion.preview') }));

    await waitFor(() => expect(screen.getAllByRole('img')).toHaveLength(3));
    expect(api.post).toHaveBeenCalledWith('/jobs', {
      kind: 'motion.still',
      params: { composition: 'violet-night-catalog', format: '9x16', props: { title: 'Nuevo' }, frames: [0, 450, 855] },
    });
    expect(screen.getByRole('img', { name: t('motion.still_alt', { frame: 450 }) }).getAttribute('src')).toBe('file://out/motion/a-9x16-450.png');

    await user.click(screen.getByRole('button', { name: t('motion.render') }));

    await waitFor(() => expect(document.querySelector('video')?.getAttribute('src')).toBe('file://out/motion/a-9x16.mp4'));
    expect(api.post).toHaveBeenLastCalledWith('/jobs', {
      kind: 'motion.render',
      params: { composition: 'violet-night-catalog', format: '9x16', props: { title: 'Nuevo' } },
    });
  });

  it('WHEN the render fails THEN its detail shows, and an unknown format keeps its id', async () => {
    compositions = async () => ({ engine_ready: true, compositions: [{ ...catalog, formats: ['21x9'] }] });
    api.get.mockImplementation(async (path: string) => {
      if (path === '/motion/compositions') return compositions();
      return { id: 8, status: 'error', error_detail: 'Remotion render failed with exit 1.' };
    });
    const user = userEvent.setup();
    renderPage();

    expect(await screen.findByText('21x9')).toBeTruthy();
    await user.click(screen.getByRole('button', { name: t('motion.render') }));

    expect(await screen.findByText('Remotion render failed with exit 1.')).toBeTruthy();
  });

  it('WHEN a composition requires audio THEN the buttons wait for the media and the job carries them', async () => {
    vi.mocked(open).mockResolvedValueOnce('C:/voz.wav').mockResolvedValueOnce('C:/words.json');
    const user = userEvent.setup();
    renderPage();

    await user.click(await screen.findByRole('combobox', { name: t('motion.composition') }));
    await user.click(await screen.findByRole('option', { name: 'violet-night-narrated' }));
    expect(screen.getByRole('button', { name: t('motion.render') }).hasAttribute('disabled')).toBe(true);

    const narration = screen.getByRole('group', { name: t('motion.media.narration') });
    await user.click(within(narration).getByRole('button', { name: t('motion.media.file') }));
    const words = screen.getByRole('group', { name: t('motion.media.words') });
    await user.click(within(words).getByRole('button', { name: t('motion.media.file') }));
    await user.click(screen.getByRole('button', { name: t('motion.render') }));

    expect(api.post).toHaveBeenCalledWith('/jobs', {
      kind: 'motion.render',
      params: {
        composition: 'violet-night-narrated',
        format: '9x16',
        props: { kicker: 'Studio' },
        narration: 'C:/voz.wav',
        words: 'C:/words.json',
      },
    });
  });
});
