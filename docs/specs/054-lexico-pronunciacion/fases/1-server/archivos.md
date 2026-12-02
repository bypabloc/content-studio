# Spec 054, fase 1: archivos

| Acción | Archivo | Verify |
| :--- | :--- | :--- |
| Crear | `server/src/content_studio/narration/lexicon.py` | `test_lexicon.py` |
| Modificar | `server/src/content_studio/services/narration.py` y `narration/parser.py` | `test_narration.py` |
| Modificar | `server/src/content_studio/narration/pipeline.py`, `tts.py`, `blocks.py` y `evaluation/review.py` | `uv run pytest server/tests/unit/src/content_studio/narration` |
