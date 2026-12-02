# Spec 049, fase 1: archivos

Rutas desde la raíz, agrupadas por módulo. Cada archivo con su verificación; cada archivo de fuente queda en 300 líneas o menos (`codigo-python.md`).

## server/src/content_studio/motion/

### Crear

- `palette.py`, `cuts.py`, `audio_events.py`, `sheets.py` — 02 §4.1 a §4.4, solo stdlib.
  - Verify: `uv run pytest server/tests/unit/src/content_studio/motion -q`
- Tests: `test_palette.py`, `test_cuts.py`, `test_audio_events.py`, `test_sheets.py` en `server/tests/unit/src/content_studio/motion/`.

### Solo lectura

- `server/src/content_studio/common/ffmpeg.py` — cómo se ubica y llama a ffmpeg.
- `docs/research/remotion-video/03-imitar-estilos.md` — reglas de clase y plantilla de ficha.
