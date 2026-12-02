// Composiciones publicadas: id, tema, tiempo, formatos y el esquema zod de sus props.
// Sin JSX: scripts/catalog.mjs lo empaqueta para escribir catalog.json (D-9).
import {z} from 'zod';
import {FORMAT_IDS} from './formats';

export const violetNightCatalogSchema = z.object({
  format: z.enum(FORMAT_IDS).default('9x16'),
  title: z.string().min(1).max(60).default('Hecho con _código_'),
  signature: z.string().min(1).max(40).default('content studio'),
});

export const CATALOG = [
  {
    id: 'violet-night-catalog',
    theme: 'violet-night',
    fps: 30,
    durationInFrames: 900,
    formats: FORMAT_IDS,
    schema: violetNightCatalogSchema,
  },
] as const;

export const catalogDocument = () =>
  CATALOG.map(({schema, formats, ...entry}) => ({
    ...entry,
    formats: [...formats],
    props: z.toJSONSchema(schema.omit({format: true}), {io: 'input'}),
  }));
