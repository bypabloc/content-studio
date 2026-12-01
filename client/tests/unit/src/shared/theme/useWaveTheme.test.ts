import { renderHook } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';

import { useWaveTheme } from '@/shared/theme/useWaveTheme';

// MutationObserver avisa después del cambio, no en el mismo instante: se espera una vuelta antes de mirar.
const flush = () => new Promise((resolve) => setTimeout(resolve, 0));

describe('useWaveTheme (PENDING 040-identidad-detalles, punto 1)', () => {
  afterEach(() => {
    document.documentElement.className = '';
    document.documentElement.removeAttribute('style');
  });

  it('al cambiar el tema entrega los colores nuevos de la onda', async () => {
    const apply = vi.fn();
    renderHook(() => useWaveTheme(apply));
    document.documentElement.style.setProperty('--wave', 'oklch(0.4 0 0)');

    document.documentElement.classList.add('dark');
    await flush();

    expect(apply).toHaveBeenCalledTimes(1);
    expect(apply.mock.calls[0][0].waveColor).toBe('oklch(0.4 0 0)');
  });

  it('no pinta al montar, y deja de escuchar al desmontar', async () => {
    const apply = vi.fn();
    const { unmount } = renderHook(() => useWaveTheme(apply));
    await flush();
    expect(apply).not.toHaveBeenCalled();

    unmount();
    document.documentElement.classList.add('dark');
    await flush();

    expect(apply).not.toHaveBeenCalled();
  });
});
