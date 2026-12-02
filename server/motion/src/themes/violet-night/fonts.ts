import {loadFont} from '@remotion/google-fonts/InterTight';

// Inter Tight con pesos y subconjunto explícitos: sin argumentos carga todo y puede vencer el render.
const upright = loadFont('normal', {weights: ['400', '500', '600', '700', '800'], subsets: ['latin']});
loadFont('italic', {weights: ['400'], subsets: ['latin']});

export const fontFamily = upright.fontFamily;

export const useVioletNightFonts = (): string => fontFamily;
