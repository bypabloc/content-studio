# Spec 057, fase 1: archivos

- Crear: `server/src/content_studio/db/chats.py`, `llm/tasks/chat.py`, `llm/prompts/chat.md` y sus tests.
- Modificar: `db/schema.py`, `llm/task_main.py`, `llm/providers/registry.py`.
  - Verify: `uv run pytest server/tests/unit/src/content_studio/db server/tests/unit/src/content_studio/llm -q`
