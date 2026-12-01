/** Los colores de la identidad que wavesurfer necesita como texto (pinta en canvas, sin clases): la onda, lo reproducido y la región. */
export interface WaveColors {
  waveColor: string;
  progressColor: string;
  regionColor: string;
  /** Limpiador: el tramo que se corta y el que se dejó fuera del corte. */
  cutColor: string;
  skipColor: string;
}

// Respaldo si el CSS aún no cargó (o en jsdom, que no calcula estilos): los valores claros de tokens.css.
const FALLBACK: WaveColors = {
  waveColor: 'oklch(0.7 0.012 65)',
  progressColor: 'oklch(0.55 0.135 62)',
  regionColor: 'oklch(0.55 0.135 62 / 0.22)',
  cutColor: 'oklch(0.54 0.2 27 / 0.32)',
  skipColor: 'oklch(0.6 0.01 65 / 0.22)',
};

/** Lee `--wave`, `--wave-progress`, `--wave-region`, `--wave-cut` y `--wave-skip` del tema activo (spec 040): ninguna pantalla escribe un color suelto. */
export function waveColors(root: Element = document.documentElement): WaveColors {
  const style = getComputedStyle(root);
  const read = (name: string, fallback: string) => style.getPropertyValue(name).trim() || fallback;
  return {
    waveColor: read('--wave', FALLBACK.waveColor),
    progressColor: read('--wave-progress', FALLBACK.progressColor),
    regionColor: read('--wave-region', FALLBACK.regionColor),
    cutColor: read('--wave-cut', FALLBACK.cutColor),
    skipColor: read('--wave-skip', FALLBACK.skipColor),
  };
}
