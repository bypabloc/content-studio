// Render de una composición con la API de Node de Remotion (D-5, D-6; spec 051, D-1 y D-2).
// Imprime el avance como JSON por línea: {"progress": 0.42, "stage": "rendering"} y al final {"done": "<ruta>"}.
// Uso: node scripts/render.mjs --entry src/index.ts --composition ID --props props.json --public-dir DIR
//      --modules <motor>/app/node_modules --out salida.mp4 [--bundle DIR | --bundle-out DIR] [--still 0,150,600]
// --bundle reutiliza un bundle ya hecho; --bundle-out lo arma ahí (sin los medios del trabajo) para la próxima vez.
// Con --still, --out lleva {frame} y sale un PNG por cuadro.
import fs from 'node:fs';
import {createRequire} from 'node:module';
import path from 'node:path';
import {parseArgs} from 'node:util';

const options = {
  entry: {type: 'string'},
  composition: {type: 'string'},
  props: {type: 'string'},
  'public-dir': {type: 'string'},
  modules: {type: 'string'},
  out: {type: 'string'},
  bundle: {type: 'string'},
  'bundle-out': {type: 'string'},
  still: {type: 'string'},
};
const {values} = parseArgs({options});
for (const name of ['entry', 'composition', 'props', 'public-dir', 'modules', 'out']) {
  if (!values[name]) {
    console.error(`Missing --${name}.`);
    process.exit(2);
  }
}
const require = createRequire(path.join(values.modules, 'noop.js'));
const {bundle} = require('@remotion/bundler');
const {renderMedia, renderStill, selectComposition} = require('@remotion/renderer');

let shown = -1;
const emit = (progress, stage) => {
  if (progress - shown < 0.01 && progress < 1) return;
  shown = progress;
  process.stdout.write(JSON.stringify({progress: Number(progress.toFixed(4)), stage}) + '\n');
};

const modules = path.resolve(values.modules);
const withModules = (config) => ({
  ...config,
  resolve: {...config.resolve, modules: [modules, 'node_modules']},
  resolveLoader: {...config.resolveLoader, modules: [modules, 'node_modules']},
});

// El bundle en caché no lleva medios: se copia junto al trabajo y su public/ es el del trabajo.
const cachedBundle = async () => {
  if (values.bundle) return path.resolve(values.bundle);
  const outDir = path.resolve(values['bundle-out']);
  const empty = path.join(path.dirname(path.resolve(values.out)), 'bundle-public');
  fs.mkdirSync(empty, {recursive: true});
  await bundle({
    entryPoint: path.resolve(values.entry),
    publicDir: empty,
    outDir,
    webpackOverride: withModules,
    onProgress: (percent) => emit((percent / 100) * 0.1, 'bundling'),
  });
  fs.rmSync(empty, {recursive: true, force: true});
  return outDir;
};

const jobBundle = path.join(path.dirname(path.resolve(values.out)), 'bundle');
try {
  const inputProps = JSON.parse(fs.readFileSync(values.props, 'utf8'));
  emit(0, 'bundling');
  let serveUrl;
  if (values.bundle || values['bundle-out']) {
    const cached = await cachedBundle();
    fs.rmSync(jobBundle, {recursive: true, force: true});
    fs.cpSync(cached, jobBundle, {recursive: true, filter: (src) => src !== path.join(cached, 'public')});
    fs.cpSync(path.resolve(values['public-dir']), path.join(jobBundle, 'public'), {recursive: true});
    serveUrl = jobBundle;
  } else {
    serveUrl = await bundle({
      entryPoint: path.resolve(values.entry),
      publicDir: path.resolve(values['public-dir']),
      webpackOverride: withModules,
      onProgress: (percent) => emit((percent / 100) * 0.1, 'bundling'),
    });
  }
  const composition = await selectComposition({serveUrl, id: values.composition, inputProps});
  if (values.still !== undefined) {
    const frames = values.still.split(',').map(Number);
    for (const [index, frame] of frames.entries()) {
      const output = values.out.replace('{frame}', String(frame));
      await renderStill({composition, serveUrl, inputProps, output, frame});
      emit(0.1 + ((index + 1) / frames.length) * 0.9, 'rendering');
    }
  } else {
    await renderMedia({
      composition,
      serveUrl,
      inputProps,
      codec: 'h264',
      crf: 18,
      audioCodec: 'aac',
      outputLocation: values.out,
      onProgress: ({progress, stitchStage}) =>
        emit(0.1 + progress * 0.9, stitchStage === 'muxing' ? 'encoding' : 'rendering'),
    });
  }
  emit(1, 'encoding');
  process.stdout.write(JSON.stringify({done: path.resolve(values.out)}) + '\n');
} catch (error) {
  console.error(error?.stack ?? String(error));
  process.exitCode = 1;
} finally {
  fs.rmSync(jobBundle, {recursive: true, force: true});
}
if (process.exitCode) process.exit(process.exitCode);
