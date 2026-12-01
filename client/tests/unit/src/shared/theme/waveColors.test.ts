import { afterEach, describe, expect, it } from 'vitest';

import { waveColors } from '@/shared/theme/waveColors';

describe('waveColors (spec 040, D-11)', () => {
  afterEach(() => document.documentElement.removeAttribute('style'));

  it('lee los tokens de la onda del tema activo', () => {
    document.documentElement.style.setProperty('--wave', 'oklch(0.5 0 0)');
    document.documentElement.style.setProperty('--wave-progress', 'oklch(0.8 0.1 75)');

    const colors = waveColors();

    expect(colors.waveColor).toBe('oklch(0.5 0 0)');
    expect(colors.progressColor).toBe('oklch(0.8 0.1 75)');
  });

  it('sin CSS cargado vuelve a los valores claros de tokens.css', () => {
    const colors = waveColors();

    expect(colors.waveColor).toMatch(/^oklch\(/);
    expect(colors.cutColor).toMatch(/^oklch\(/);
    expect(colors.skipColor).toMatch(/^oklch\(/);
  });
});
