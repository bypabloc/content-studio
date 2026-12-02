import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';

import { StillPreview } from '@/features/motion/StillPreview';
import { t } from '@/shared/i18n/t';

const { api } = vi.hoisted(() => ({
  api: { get: vi.fn(), put: vi.fn(), post: vi.fn(), del: vi.fn(), fileUrl: (path: string) => `file://${path}` },
}));
vi.mock('@/shared/api/context', () => ({ useApi: () => api }));

const wrap = (node: React.ReactNode) =>
  render(<QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>{node}</QueryClientProvider>);

afterEach(() => {
  cleanup();
  vi.clearAllMocks();
});

describe('StillPreview (spec 051, AC-5)', () => {
  it('WHEN there are no valid params THEN the preview button is disabled', () => {
    wrap(<StillPreview params={null} frames={[0]} />);

    expect(screen.getByRole('button', { name: t('motion.preview') }).hasAttribute('disabled')).toBe(true);
  });

  it('WHEN the job fails THEN it shows its detail', async () => {
    api.post.mockResolvedValue({ id: 3, status: 'queued' });
    api.get.mockResolvedValue({ id: 3, status: 'error', error_detail: 'Remotion render failed' });
    wrap(<StillPreview params={{ composition: 'a', format: '9x16', props: {} }} frames={[0, 10]} />);

    fireEvent.click(screen.getByRole('button', { name: t('motion.preview') }));

    expect(await screen.findByText('Remotion render failed')).toBeTruthy();
    expect(api.post).toHaveBeenCalledWith('/jobs', { kind: 'motion.still', params: { composition: 'a', format: '9x16', props: {}, frames: [0, 10] } });
  });
});
