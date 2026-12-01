import { useEffect, useRef } from 'react';

import { type WaveColors, waveColors } from './waveColors';

/**
 * Repinta una onda al cambiar el tema: wavesurfer pinta en canvas y lee sus colores una sola vez, al crearse. Observa la
 * clase de `<html>` (la pone `useTheme`) y entrega los colores nuevos a `apply`; al montar no hace nada.
 */
export function useWaveTheme(apply: (colors: WaveColors) => void): void {
  const latest = useRef(apply);
  useEffect(() => {
    latest.current = apply;
  });
  useEffect(() => {
    const observer = new MutationObserver(() => latest.current(waveColors()));
    observer.observe(document.documentElement, { attributes: true, attributeFilter: ['class'] });
    return () => observer.disconnect();
  }, []);
}
