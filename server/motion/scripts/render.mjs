// Render de una composición con la API de Node de Remotion (D-5, D-6).
// Imprime el avance como JSON por línea: {"progress": 0.42, "stage": "rendering"} y al final {"done": "<ruta>"}.
// Uso: node scripts/render.mjs --entry src/index.ts --composition ID --props props.json --public-dir DIR
//      --modules <motor>/app/node_modules --out salida.mp4 [--still N]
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

try {
  const inputProps = JSON.parse(fs.readFileSync(values.props, 'utf8'));
  emit(0, 'bundling');
  const serveUrl = await bundle({
    entryPoint: path.resolve(values.entry),
    publicDir: path.resolve(values['public-dir']),
    webpackOverride: withModules,
    onProgress: (percent) => emit((percent / 100) * 0.1, 'bundling'),
  });
  const composition = await selectComposition({serveUrl, id: values.composition, inputProps});
  if (values.still !== undefined) {
    await renderStill({composition, serveUrl, inputProps, output: values.out, frame: Number(values.still)});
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
  process.exit(1);
}
