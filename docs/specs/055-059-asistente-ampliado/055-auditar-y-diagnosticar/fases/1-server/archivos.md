# Spec 055, fase 1: archivos

## server/src/content_studio/llm/

### Crear

- `llm/tasks/script_audit.py`, `llm/prompts/script_audit.md` — tarea de auditoría.
  - Verify: `uv run pytest server/tests/unit/src/content_studio/llm/tasks/test_script_audit.py -q`
- `llm/tasks/job_diagnose.py`, `llm/prompts/job_diagnose.md` — diagnóstico.
  - Verify: `uv run pytest server/tests/unit/src/content_studio/llm/tasks/test_job_diagnose.py -q`

### Modificar

- `llm/task_main.py` (`TASKS`), `llm/providers/registry.py` (`GROUPS`), el CLI de `studio llm`.
  - Verify: `uv run pytest server/tests/unit/src/content_studio/cli -q`
- `messages/{es,en,pt}.json` — códigos de error nuevos (`job_not_failed`).

### Solo lectura

- `llm/tasks/publish.py` — patrón de `prepare`.
