import { expect, type Page } from '@playwright/test';
import { readFileSync } from 'node:fs';
import type { Replies } from './app';

const compositions = JSON.parse(readFileSync(new URL('../_api/motion/compositions.json', import.meta.url), 'utf8')) as {
  engine_ready: boolean;
  compositions: unknown[];
};

// Un PNG de 1×1: los cuadros fijos se ven como imágenes reales, sin depender de un render.
const PIXEL = Buffer.from(
  'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==',
  'base64',
);

/** Los trabajos terminados que ofrecen los selectores «Del historial» y lo que dejó cada uno. */
const HISTORY = [
  { id: 11, kind: 'narration', status: 'done', starred: false, params: {}, output_dir: 'C:/fake/out/narration/11' },
  { id: 12, kind: 'transcribe', status: 'done', starred: false, params: {}, output_dir: 'C:/fake/out/transcribe/12' },
  { id: 13, kind: 'music', status: 'done', starred: false, params: {}, output_dir: 'C:/fake/out/music/13' },
];
export const OUTPUTS: Record<string, string[]> = {
  '/jobs/11/outputs': ['C:/fake/out/narration/11/script.json', 'C:/fake/out/narration/11/voz.wav'],
  '/jobs/12/outputs': ['C:/fake/out/transcribe/12/words.srt', 'C:/fake/out/transcribe/12/words.json'],
  '/jobs/13/outputs': ['C:/fake/out/music/13/lofi.wav'],
};
const STILLS = [0, 150, 255].map((frame) => ({ frame, path: `C:/fake/out/motion/21/violet-night-narrated-9x16-${frame}.png` }));

/** Responde la sección Motion: el catálogo (con o sin motor), el historial y los dos trabajos, que terminan al pedirlos. */
export function motionReplies(options: { engineReady: boolean }): Replies {
  return ({ method, path, search, body }) => {
    if (method === 'GET' && path === '/motion/compositions') return { ...compositions, engine_ready: options.engineReady };
    if (method === 'GET' && path === '/jobs' && search.includes('status=done')) return HISTORY;
    if (method === 'GET' && path in OUTPUTS) return OUTPUTS[path];
    if (method === 'POST' && path === '/jobs') {
      const kind = (body as { kind: string }).kind;
      return { id: kind === 'motion.still' ? 21 : 22, kind, status: 'queued', params: {}, progress: 0 };
    }
    if (method === 'GET' && path === '/jobs/21') return { id: 21, kind: 'motion.still', status: 'done', params: {}, progress: 1, result: { stills: STILLS } };
    if (method === 'GET' && path === '/jobs/22') {
      return { id: 22, kind: 'motion.render', status: 'done', params: {}, progress: 1, result: { path: 'C:/fake/out/motion/22/violet-night-narrated-9x16.mp4' } };
    }
    if (method === 'GET' && path === '/files' && search.includes('.png')) return { contentType: 'image/png', body: PIXEL };
    return undefined;
  };
}

/** Lleva a la sección Motion desde la barra lateral. */
export async function goToMotion(page: Page): Promise<void> {
  await page.getByRole('navigation').getByRole('link', { name: 'Motion' }).click();
  await expect(page.getByRole('main').getByRole('heading', { name: 'Motion', level: 2, exact: true })).toBeVisible();
}
