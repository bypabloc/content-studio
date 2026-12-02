import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { act, renderHook, waitFor } from '@testing-library/react';
import { createElement, type ReactNode } from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import {
  useChooseTake,
  useImportSpan,
  useSourcePeaks,
  useStyleTakes,
  useSuggestSpans,
  useTakeDetail,
  useUploadTake,
} from '@/features/recording/useTakes';

const { api } = vi.hoisted(() => ({ api: { get: vi.fn(), post: vi.fn(), upload: vi.fn() } }));
vi.mock('@/shared/api/context', () => ({ useApi: () => api }));

function wrapperWith(client: QueryClient) {
  return ({ children }: { children: ReactNode }) => createElement(QueryClientProvider, { client }, children);
}

beforeEach(() => {
  vi.clearAllMocks();
});

describe('useTakes (spec 010, D-3)', () => {
  it('useStyleTakes pide los números de las tomas del estilo', async () => {
    api.get.mockResolvedValue({ style: 'expert', takes: [1, 2] });

    const { result } = renderHook(() => useStyleTakes('spec-010', 'expert'), { wrapper: wrapperWith(new QueryClient()) });

    await waitFor(() => expect(result.current.data?.takes).toEqual([1, 2]));
    expect(api.get).toHaveBeenCalledWith('/voices/profiles/spec-010/takes/expert');
  });

  it('useTakeDetail vuelve a pedir la toma mientras no tiene chequeo', async () => {
    api.get
      .mockResolvedValueOnce({ take: 1, path: 'p', check: null })
      .mockResolvedValue({ take: 1, path: 'p', check: { verdict: 'ok' } });

    const { result } = renderHook(() => useTakeDetail('spec-010', 'expert', 1), { wrapper: wrapperWith(new QueryClient()) });

    await waitFor(() => expect(result.current.data?.check).toEqual({ verdict: 'ok' }), { timeout: 4000 });
    expect(api.get).toHaveBeenCalledWith('/voices/profiles/spec-010/takes/expert/1');
  });

  it('useUploadTake sube el WAV crudo a la ruta del estilo y refresca las tomas', async () => {
    api.upload.mockResolvedValue({ style: 'expert', take: 1, job: 4 });
    const client = new QueryClient();
    const invalidate = vi.spyOn(client, 'invalidateQueries');
    const { result } = renderHook(() => useUploadTake('spec-010', 'expert'), { wrapper: wrapperWith(client) });
    const wav = new Uint8Array([82, 73, 70, 70]);

    await act(async () => {
      await result.current.mutateAsync(wav);
    });

    expect(api.upload).toHaveBeenCalledWith('/voices/profiles/spec-010/takes/expert', wav, 'audio/wav');
    expect(invalidate).toHaveBeenCalledWith({ queryKey: ['voices'] });
  });

  it('useChooseTake manda la toma a la referencia del estilo', async () => {
    api.post.mockResolvedValue({ style: 'expert', take: 2 });
    const { result } = renderHook(() => useChooseTake('spec-010', 'expert'), { wrapper: wrapperWith(new QueryClient()) });

    await act(async () => {
      await result.current.mutateAsync(2);
    });

    expect(api.post).toHaveBeenCalledWith('/voices/profiles/spec-010/takes/expert/2/choose');
  });

  it('useImportSpan manda el tramo con el permiso del dueño y refresca las tomas', async () => {
    api.post.mockResolvedValue({ style: 'expert', take: 1, job: 5 });
    const client = new QueryClient();
    const invalidate = vi.spyOn(client, 'invalidateQueries');
    const { result } = renderHook(() => useImportSpan('spec-010'), { wrapper: wrapperWith(client) });

    await act(async () => {
      await result.current.mutateAsync({ path: 'C:/videos/charla.mp4', start: 2, end: 12, style: 'expert' });
    });

    expect(api.post).toHaveBeenCalledWith('/voices/profiles/spec-010/import', {
      path: 'C:/videos/charla.mp4',
      start: 2,
      end: 12,
      style: 'expert',
      consent: true,
    });
    expect(invalidate).toHaveBeenCalledWith({ queryKey: ['voices'] });
  });

  it('useSourcePeaks pide la duración y los picos del origen para su onda', async () => {
    api.get.mockResolvedValue({ duration: 20, peaks: [0.2, 0.6] });

    const { result } = renderHook(() => useSourcePeaks('C:/videos/charla.mp4'), { wrapper: wrapperWith(new QueryClient()) });

    await waitFor(() => expect(result.current.data).toEqual({ duration: 20, peaks: [0.2, 0.6] }));
    expect(api.get).toHaveBeenCalledWith(`/voices/import/peaks?path=${encodeURIComponent('C:/videos/charla.mp4')}&n=800`);
  });

  it('useSourcePeaks sin archivo no pide nada', () => {
    renderHook(() => useSourcePeaks(''), { wrapper: wrapperWith(new QueryClient()) });

    expect(api.get).not.toHaveBeenCalled();
  });
});

describe('useSuggestSpans (spec 047, AC-6)', () => {
  it('transcribe el archivo en la cola, espera el trabajo y trae los tramos', async () => {
    const spans = [{ start: 1, end: 11, text: 'hola', score: 0.9 }];
    api.post.mockResolvedValue({ id: 5 });
    api.get.mockImplementation(async (path: string) => (path === '/jobs/5' ? { status: 'done' } : { spans }));
    const { result } = renderHook(() => useSuggestSpans('C:/podcast.mp3'), { wrapper: wrapperWith(new QueryClient()) });

    expect(result.current.state).toBe('idle');
    act(() => result.current.suggest());

    await waitFor(() => expect(result.current.state).toBe('done'));
    expect(api.post).toHaveBeenCalledWith('/jobs', {
      kind: 'transcribe',
      params: { input: 'C:/podcast.mp3', model: 'large-v3-turbo', language: 'auto' },
    });
    expect(api.get).toHaveBeenCalledWith('/voices/import/suggest?job=5');
    expect(result.current.spans).toEqual(spans);
  });

  it('un trabajo que termina con error deja el estado en error', async () => {
    api.post.mockResolvedValue({ id: 6 });
    api.get.mockResolvedValue({ status: 'error' });
    const { result } = renderHook(() => useSuggestSpans('C:/roto.mp3'), { wrapper: wrapperWith(new QueryClient()) });

    act(() => result.current.suggest());

    await waitFor(() => expect(result.current.state).toBe('error'));
  });
});
