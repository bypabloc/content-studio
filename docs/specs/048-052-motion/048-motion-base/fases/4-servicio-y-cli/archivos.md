# Spec 048, fase 4: archivos

Rutas desde la raíz, agrupadas por módulo. Cada archivo con su verificación; cada archivo de fuente queda en 300 líneas o menos (`codigo-python.md`).

## server/src/content_studio/

### Crear

- `server/src/content_studio/services/motion_render.py` — 02 §4.4.
  - Verify: `uv run pytest server/tests/unit/src/content_studio/services/test_motion_render.py -q`
- `server/src/content_studio/motion/engine.py`, `render_main.py`.
  - Verify: `uv run pytest server/tests/unit/src/content_studio/motion -q`
- `server/src/content_studio/cli/motion.py` — `motion render` y `motion list`.
  - Verify: `uv run studio motion --help | cat` y `uv run studio motion render --composition nope | cat` (exit 2, `unknown_composition`)

### Modificar

- `server/src/content_studio/services/registry.py` — `'motion.render': motion_render`.
  - Verify: `uv run pytest server/tests/unit/src/content_studio/services/test_registry.py -q`
- `server/src/content_studio/cli/main.py` — `motion_cli.add_parser(sub, _db_flag)`.
- `server/src/content_studio/messages/{es,en,pt}.json` — claves de 02 §5, en orden alfabético.
  - Verify: `python -m devtools test-runner --type=i18n`
- Tests: `test_motion_render.py`, `test_render_main.py`.

### Solo lectura

- `server/src/content_studio/services/editor_render.py` — patrón de `result(output_dir)`.
- `server/src/content_studio/cli/submit.py` — cómo encola un subcomando.
