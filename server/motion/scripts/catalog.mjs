// Escribe o comprueba (--check) catalog.json desde los esquemas zod de src/catalog.ts (D-9).
// Uso: node scripts/catalog.mjs --modules <motor>/app/node_modules [--check]
import fs from 'node:fs';
import {createRequire} from 'node:module';
import os from 'node:os';
import path from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {parseArgs} from 'node:util';

const {values} = parseArgs({options: {modules: {type: 'string'}, check: {type: 'boolean', default: false}}});
if (!values.modules) {
  console.error('Missing --modules <engine>/app/node_modules.');
  process.exit(2);
}
const project = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const target = path.join(project, 'catalog.json');
const require = createRequire(path.join(values.modules, 'noop.js'));
const esbuild = require('esbuild');
const bundled = path.join(os.tmpdir(), `content-studio-catalog-${process.pid}.mjs`);
try {
  await esbuild.build({
    entryPoints: [path.join(project, 'src', 'catalog.ts')],
    bundle: true,
    format: 'esm',
    platform: 'node',
    outfile: bundled,
    nodePaths: [values.modules],
    logLevel: 'silent',
  });
  const {catalogDocument} = await import(pathToFileURL(bundled).href);
  const text = JSON.stringify(catalogDocument(), null, 2) + '\n';
  if (values.check) {
    const current = fs.existsSync(target) ? fs.readFileSync(target, 'utf8').replace(/\r\n/g, '\n') : '';
    if (current !== text) {
      console.error('catalog.json is out of date. Run: node scripts/catalog.mjs --modules <engine>/app/node_modules');
      process.exit(1);
    }
  } else {
    fs.writeFileSync(target, text);
  }
} finally {
  fs.rmSync(bundled, {force: true});
}
