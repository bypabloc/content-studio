# Spec 056, fase 1: archivos

### Crear

- `llm/tasks/script_draft.py`, `motion_props.py`, `library_tags.py` y sus prompts en `llm/prompts/`; tests espejo.
  - Verify: `uv run pytest server/tests/unit/src/content_studio/llm/tasks -q`

### Modificar

- `llm/task_main.py`, `llm/providers/registry.py`, `cli/llm.py`, `messages/{es,en,pt}.json`.
