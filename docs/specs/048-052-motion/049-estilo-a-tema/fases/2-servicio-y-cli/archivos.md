# Spec 049, fase 2: archivos

Rutas desde la raíz, agrupadas por módulo. Cada archivo con su verificación; cada archivo de fuente queda en 300 líneas o menos (`codigo-python.md`).

## server/src/content_studio/

### Crear

- `motion/analyze_main.py`, `motion/pick.py`, `motion/compare.py`, `services/motion_analyze.py`.
  - Verify: `uv run pytest server/tests/unit/src/content_studio/motion server/tests/unit/src/content_studio/services -q`

### Modificar

- `services/registry.py` — `'motion.analyze': motion_analyze`.
- `cli/motion.py` — subcomandos `analyze`, `pick` y `compare`.
  - Verify: `uv run studio motion analyze --help | cat`, `uv run studio motion pick --help | cat`
- `messages/{es,en,pt}.json` — claves de 02 §5.
  - Verify: `python -m devtools test-runner --type=i18n`
