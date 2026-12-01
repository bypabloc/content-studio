import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';

// Tokens que los componentes de klinikae usan y content-studio no definía (spec 008, D-6). Las sombras se
// guardan como `--ui-shadow*` (como en klinikae) y se exponen como utilidades `shadow-ui*` en `@theme inline`.
// Los de la última línea los necesitan las primitivas de shadcn y el AppShell.
const TOKENS = [
  'foreground-secondary',
  'primary-hover',
  'destructive-soft',
  'success',
  'success-soft',
  'accent-foreground',
  'ui-shadow',
  'ui-shadow-sm',
  'ui-shadow-lg',
  'popover',
  'popover-foreground',
  'secondary',
  'secondary-foreground',
  'sidebar',
  'sidebar-foreground',
  'sidebar-accent',
  'sidebar-border',
  'chart-1',
  'wave',
  'wave-progress',
  'wave-region',
  'wave-cut',
  'wave-skip',
  'stage',
];

// Vitest no procesa CSS (devolvería vacío): se lee el archivo tal cual desde la raíz del client.
const css = readFileSync(resolve(import.meta.dirname, '../../../../src/styles/tokens.css'), 'utf-8');

/** El cuerpo de un bloque de CSS, p. ej. `:root { ... }` o `.dark { ... }`. */
function block(selector: string): string {
  const start = css.indexOf(`${selector} {`);
  if (start < 0) throw new Error(`no existe el bloque ${selector}`);
  return css.slice(start, css.indexOf('}', start));
}

/** Valor de una variable dentro de un bloque. */
function valueOf(scope: string, name: string): string {
  const match = new RegExp(`--${name}:\\s*([^;]+);`).exec(scope);
  if (!match) throw new Error(`falta --${name}`);
  return match[1].trim();
}

/** oklch(L C H) → luminancia relativa WCAG (solo colores opacos). */
function luminance(color: string): number {
  const match = /oklch\(\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*\)/.exec(color);
  if (!match) throw new Error(`no es oklch opaco: ${color}`);
  const [L, C, H] = [Number(match[1]), Number(match[2]), Number(match[3])];
  const a = C * Math.cos((H * Math.PI) / 180);
  const b = C * Math.sin((H * Math.PI) / 180);
  const l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3;
  const m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3;
  const s = (L - 0.0894841775 * a - 1.291485548 * b) ** 3;
  const clamp = (v: number) => Math.min(1, Math.max(0, v));
  const r = clamp(4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s);
  const g = clamp(-1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s);
  const bl = clamp(-0.0041960863 * l - 0.7034186147 * m + 1.707614701 * s);
  return 0.2126 * r + 0.7152 * g + 0.0722 * bl;
}

function contrast(a: string, b: string): number {
  const [hi, lo] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return (hi + 0.05) / (lo + 0.05);
}

describe.each([
  [':root', 'claro'],
  ['.dark', 'oscuro'],
])('tokens en %s (%s)', (selector) => {
  it.each(TOKENS)('define --%s', (token) => {
    expect(() => valueOf(block(selector), token)).not.toThrow();
  });
});

// El radio no depende del tema: vive solo en :root.
it('define --radius en :root', () => {
  expect(() => valueOf(block(':root'), 'radius')).not.toThrow();
});

// Identidad «Señal» (spec 040, docs/research/identidad-visual/02-color.md): texto 4,5:1 (WCAG 1.4.3) y bordes de
// campo y foco 3:1 (WCAG 1.4.11), en claro y en oscuro.
const PAIRS: [string, string, number][] = [
  ['foreground', 'background', 4.5],
  ['foreground', 'card', 4.5],
  ['foreground', 'muted', 4.5],
  ['foreground-secondary', 'background', 4.5],
  ['foreground-secondary', 'card', 4.5],
  ['muted-foreground', 'background', 4.5],
  ['muted-foreground', 'card', 4.5],
  ['muted-foreground', 'muted', 4.5],
  ['primary-foreground', 'primary', 4.5],
  ['primary-foreground', 'primary-hover', 4.5],
  ['primary', 'background', 4.5],
  ['primary', 'card', 4.5],
  ['accent-foreground', 'accent', 4.5],
  ['secondary-foreground', 'secondary', 4.5],
  ['destructive', 'background', 4.5],
  ['destructive', 'card', 4.5],
  ['destructive', 'destructive-soft', 4.5],
  ['card', 'destructive', 4.5],
  ['success', 'background', 4.5],
  ['success', 'success-soft', 4.5],
  ['sidebar-foreground', 'sidebar', 4.5],
  ['sidebar-accent-foreground', 'sidebar-accent', 4.5],
  ['input', 'card', 3],
  ['input', 'background', 3],
  ['ring', 'background', 3],
  ['ring', 'card', 3],
];

describe.each([
  [':root', 'claro'],
  ['.dark', 'oscuro'],
])('contraste de la identidad en %s (%s)', (selector) => {
  it.each(PAIRS)('--%s sobre --%s llega a %s:1', (text, surface, minimum) => {
    const scope = block(selector);

    expect(contrast(valueOf(scope, text), valueOf(scope, surface))).toBeGreaterThanOrEqual(minimum);
  });
});

it('la vista previa de video (--stage) no tiene tinte: croma 0 en los dos temas (spec 040, D-11)', () => {
  for (const selector of [':root', '.dark']) expect(valueOf(block(selector), 'stage')).toMatch(/^oklch\([\d.]+ 0 0\)$/);
});
