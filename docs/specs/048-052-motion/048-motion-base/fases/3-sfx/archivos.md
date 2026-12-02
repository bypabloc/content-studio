# Spec 048, fase 3: archivos

Rutas desde la raíz, agrupadas por módulo. Cada archivo con su verificación; cada archivo de fuente queda en 300 líneas o menos (`codigo-python.md`).

## server/src/content_studio/motion/

### Crear

- `server/src/content_studio/motion/sfx.py` — `KINDS` y `ensure(folder)`, solo stdlib.
  - Verify: `uv run pytest server/tests/unit/src/content_studio/motion/test_sfx.py -q`
- `server/tests/unit/src/content_studio/motion/test_sfx.py`.

### Solo lectura

- `.git-hooks/pre-commit` — rechaza audio en el staging: los WAV nunca se versionan.
