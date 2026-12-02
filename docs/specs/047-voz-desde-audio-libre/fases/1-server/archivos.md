# Spec 047, fase 1: archivos

| Acción | Archivo | Verify |
| :--- | :--- | :--- |
| Crear | `server/src/content_studio/narration/span_suggest.py` | `test_span_suggest.py` |
| Modificar | `server/src/content_studio/narration/profile_takes.py` | `test_profile_takes.py` |
| Modificar | `server/src/content_studio/services/voice_check.py` | `test_voice_check.py` |
| Modificar | `server/src/content_studio/api/routes/voices_import.py` | `test_voices_import.py` |
| Modificar | `server/src/content_studio/messages/{es,en,pt}.json` | `test-runner --type=i18n` |
| Crear o modificar | Los tests de cada ciclo y `server/tests/integration/test_bugs.py` | `uv run pytest` |
