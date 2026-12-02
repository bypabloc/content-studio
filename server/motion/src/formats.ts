// Formatos de salida (D-7): un lienzo de 1080×1920 por tema que Stage escala a cada uno.
export const FORMATS = {
  '16x9': {width: 1920, height: 1080},
  '9x16': {width: 1080, height: 1920},
  '4x5': {width: 1080, height: 1350},
  '1x1': {width: 1080, height: 1080},
} as const;

export type FormatId = keyof typeof FORMATS;

export const FORMAT_IDS = ['9x16', '4x5', '1x1', '16x9'] as const satisfies readonly FormatId[];
