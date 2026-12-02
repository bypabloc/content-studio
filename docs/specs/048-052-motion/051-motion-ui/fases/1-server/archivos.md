# Spec 051, fase 1: archivos

Rutas desde la raíz, agrupadas por módulo. Cada archivo con su verificación; cada archivo de fuente queda en 300 líneas o menos (`codigo-python.md`).

## server/

### Crear

- `server/src/content_studio/motion/bundle_cache.py`, `server/src/content_studio/services/motion_still.py`, `server/src/content_studio/api/routes/motion.py`.
  - Verify: `uv run pytest server/tests/unit/src/content_studio/motion server/tests/unit/src/content_studio/services server/tests/unit/src/content_studio/api -q`

### Modificar

- `server/src/content_studio/motion/render_main.py`, `server/motion/scripts/render.mjs`, `server/src/content_studio/services/registry.py`, el registro de rutas de `api/`.
- `server/src/content_studio/messages/{es,en,pt}.json` — `error.invalid_still_frames`.
- `client/src/shared/api/schema.d.ts` — con `gen:api`.
  - Verify: `bun run --cwd client typecheck`
