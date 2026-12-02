// Composiciones publicadas: id, tema, tiempo, formatos, lo que requieren y el esquema zod de sus props.
// Sin JSX: scripts/catalog.mjs lo empaqueta para escribir catalog.json (D-9 de la spec 048).
import {z} from 'zod';
import {FORMAT_IDS} from './formats';

const catalogProps = z.object({
  title: z.string().min(1).max(60).default('Hecho con _código_'),
  signature: z.string().min(1).max(40).default('content studio'),
});

export const violetNightCatalogSchema = catalogProps.extend({format: z.enum(FORMAT_IDS).default('9x16')});

const COMPONENTS = ['Headline', 'Counter', 'StatCard', 'NoteCard', 'LineIcon', 'Stamp', 'Phone'] as const;
const NARRATED_FORMATS = ['9x16', '4x5', '1x1'] as const;

// Un beat como lo pide quien usa la composición: en qué palabra cae (índice o texto) y qué muestra.
const requestedBeat = z.object({
  word: z.number().int().min(0).optional(),
  text: z.string().min(1).optional(),
  component: z.enum(COMPONENTS),
  props: z.record(z.string(), z.unknown()).default({}),
});

const narratedProps = z.object({
  kicker: z.string().max(40).default('Content Studio'),
  title: z.string().min(1).max(60).default('Del audio al _video_'),
  keywords: z.array(z.string().min(1)).default([]),
  beats: z.array(requestedBeat).default([]),
  signature: z.string().max(40).default(''),
});

// Lo que agrega render_main (spec 050): beats en cuadros, subtítulos, audio y duración.
export const violetNightNarratedSchema = narratedProps.extend({
  format: z.enum(NARRATED_FORMATS).default('9x16'),
  beats: z.array(requestedBeat.extend({at: z.number().int(), until: z.number().int()})).default([]),
  captions: z.array(z.object({at: z.number().int(), until: z.number().int(), text: z.string()})).default([]),
  audio: z
    .object({narration: z.string().optional(), music: z.string().optional(), musicVolume: z.number().min(0).max(1)})
    .default({musicVolume: 0.18}),
  durationInFrames: z.number().int().positive().default(300),
});

export const CATALOG = [
  {
    id: 'violet-night-catalog',
    theme: 'violet-night',
    fps: 30,
    durationInFrames: 900,
    formats: FORMAT_IDS,
    requires: [],
    props: catalogProps,
  },
  {
    id: 'violet-night-narrated',
    theme: 'violet-night',
    fps: 30,
    durationInFrames: 300,
    formats: NARRATED_FORMATS,
    requires: ['narration', 'words'],
    props: narratedProps,
  },
] as const;

export const catalogDocument = () =>
  CATALOG.map(({props, formats, requires, ...entry}) => ({
    ...entry,
    formats: [...formats],
    requires: [...requires],
    props: z.toJSONSchema(props, {io: 'input'}),
  }));
