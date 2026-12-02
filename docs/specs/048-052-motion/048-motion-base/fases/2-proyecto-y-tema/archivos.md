# Spec 048, fase 2: archivos

Rutas desde la raíz, agrupadas por módulo. Cada archivo con su verificación; cada archivo de fuente queda en 300 líneas o menos (`codigo-python.md`).

## server/motion/

### Crear

- `server/motion/package.json`, `package-lock.json` (generado con `node npm-cli.js install` del motor, una vez), `tsconfig.json`, `catalog.json`.
  - Verify: `uv run pytest server/tests/unit/src/content_studio/motion/test_catalog.py -q`
- `server/motion/scripts/render.mjs`, `server/motion/scripts/catalog.mjs` — 02 §4.2.
  - Verify: `uv run pytest -m local server/tests/integration/test_motion.py -q` (en la verificación final)
- `server/motion/src/index.ts`, `Root.tsx`, `formats.ts`, `compositions/VioletNightCatalog.tsx`.
- `server/motion/src/themes/violet-night/` — los archivos de 02 §4.3, cada uno de 300 líneas o menos.
  - Verify: `uv run pytest tests/validators -q`

## server/src/content_studio/motion/

### Crear

- `server/src/content_studio/motion/__init__.py`, `catalog.py`.
  - Verify: `uv run pytest server/tests/unit/src/content_studio/motion -q`

## tests/

### Crear

- `tests/validators/test_motion_sources.py`.
- `server/tests/unit/src/content_studio/motion/test_catalog.py`, `server/tests/integration/test_motion.py` (`-m local`: `tsc --noEmit`, catálogo al día, y en la verificación final el cuadro fijo de AC-9).

### Solo lectura

- `tests/validators/file-size.json` — ya cubre `.ts`, `.tsx` y `.mjs` en `server/motion/`.
- `.gitignore` — agregar `server/motion/node_modules/` por si alguien corre npm ahí.
