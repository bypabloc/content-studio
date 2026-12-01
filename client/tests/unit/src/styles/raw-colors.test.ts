import { readdirSync, readFileSync } from 'node:fs';
import { join, relative, resolve } from 'node:path';
import { expect, it } from 'vitest';

// Identidad «Señal» (spec 040, docs/research/identidad-visual/06-hacer-cumplir.md): las pantallas pintan con tokens.
// Un hex, un oklch()/rgb() literal o una clase de la paleta de Tailwind en un .tsx no cambia con el tema ni con la
// identidad. Las excepciones son colores de contenido del usuario o sobre el video, cada una con su motivo.
const SRC = resolve(import.meta.dirname, '../../../../src');

const ALLOWED: Record<string, string> = {
  'shared/components/shadcn': 'código copiado de shadcn: fondos de diálogo en negro translúcido',
  'shared/components/organisms/UICommandPalette/index.tsx': 'fondo de la paleta en negro translúcido, igual en los dos temas',
  'features/editor/preview/Viewer.tsx': 'guías de zona segura en blanco translúcido sobre el video',
  'features/editor/EditorWorkspace.tsx': 'color por defecto de un marcador: dato del documento del usuario',
  'features/editor/EffectsInspector.tsx': 'verde del chroma por defecto: valor del efecto',
  'features/subtitles/CueList.tsx': 'color de una palabra clave: dato del subtítulo',
  'features/speakers/SpeakerTimeline.tsx': 'color de respaldo de un hablante: dato del contenido',
};

const RAW = [
  /#[0-9a-fA-F]{3,8}\b(?![\w-])/,
  /\b(?:oklch|rgba?|hsla?)\(/,
  /\b(?:bg|text|border|ring|fill|stroke|from|via|to|outline|decoration|shadow)-(?:slate|gray|zinc|neutral|stone|red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose|white|black)(?:-\d{2,3})?\b/,
];

function tsxFiles(dir: string): string[] {
  return readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const path = join(dir, entry.name);
    if (entry.isDirectory()) return tsxFiles(path);
    return entry.name.endsWith('.tsx') ? [path] : [];
  });
}

it('ninguna pantalla escribe un color suelto: solo tokens de tokens.css (spec 040)', () => {
  const offenders = tsxFiles(SRC)
    .map((path) => relative(SRC, path).replaceAll('\\', '/'))
    .filter((path) => !Object.keys(ALLOWED).some((allowed) => path.startsWith(allowed)))
    .flatMap((path) =>
      readFileSync(join(SRC, path), 'utf-8')
        .split('\n')
        .flatMap((line, index) => (RAW.some((pattern) => pattern.test(line)) ? [`${path}:${index + 1}: ${line.trim()}`] : [])),
    );

  expect(offenders).toEqual([]);
});
