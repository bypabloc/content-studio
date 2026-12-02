# Spec 050, fase 2: archivos

Rutas desde la raíz, agrupadas por módulo. Cada archivo con su verificación; cada archivo de fuente queda en 300 líneas o menos (`codigo-python.md`).

## server/src/content_studio/

### Modificar

- `services/motion_render.py`, `cli/motion.py`, `motion/render_main.py`, `motion/catalog.py` (lee `requires`).
  - Verify: `uv run pytest server/tests/unit/src/content_studio/services server/tests/unit/src/content_studio/motion -q`
- `messages/{es,en,pt}.json` — claves de 02 §5.
  - Verify: `python -m devtools test-runner --type=i18n`

### Solo lectura

- `server/src/content_studio/media/normalize.py` — `normalize` y `target_lufs`.
