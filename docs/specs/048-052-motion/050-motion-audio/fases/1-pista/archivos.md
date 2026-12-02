# Spec 050, fase 1: archivos

Rutas desde la raíz, agrupadas por módulo. Cada archivo con su verificación; cada archivo de fuente queda en 300 líneas o menos (`codigo-python.md`).

## server/src/content_studio/motion/

### Crear

- `track.py` — 02 §4.
  - Verify: `uv run pytest server/tests/unit/src/content_studio/motion/test_track.py -q`
- `server/tests/unit/src/content_studio/motion/test_track.py`.

### Solo lectura

- `server/src/content_studio/transcription/transcribe_main.py` — forma de `words.json` (`words_payload`).
