# Spec 050, fase 3: archivos

Rutas desde la raíz, agrupadas por módulo. Cada archivo con su verificación; cada archivo de fuente queda en 300 líneas o menos (`codigo-python.md`).

## server/motion/

### Crear

- `server/motion/src/compositions/VioletNightNarrated.tsx` — 02 §4.
  - Verify: `uv run pytest tests/validators/test_motion_sources.py -q`

### Modificar

- `server/motion/src/Root.tsx`, `server/motion/catalog.json` (con `node scripts/catalog.mjs`).
  - Verify: `uv run pytest server/tests/unit/src/content_studio/motion/test_catalog.py -q`
- `docs/process/01-done/motion.md` — «Qué hace hoy» con narración y música.
