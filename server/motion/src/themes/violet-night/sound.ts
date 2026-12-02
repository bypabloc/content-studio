// Mapa de sonido de violet-night: tipo → archivo sintetizado (content_studio/motion/sfx.py) y volumen.
export const SFX = {
  pan: {volume: 0.45},
  land: {volume: 0.7},
  reveal: {volume: 0.6},
  pop: {volume: 0.5},
  type: {volume: 0.3},
  click: {volume: 0.5},
  rise: {volume: 0.4},
  count: {volume: 0.18},
  chime: {volume: 0.35},
  page: {volume: 0.45},
  switch: {volume: 0.45},
} as const;

export type SfxKind = keyof typeof SFX;

export const COUNT_EVERY = 3; // un tic de contador cada 3 cuadros

export const sfxFile = (kind: SfxKind): string => `sfx/violet-night/${kind}.wav`;
