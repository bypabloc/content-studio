# Spec 044, fase 2: archivos

### Crear

- `server/src/content_studio/llm/providers/chatgpt.py` — D-7, D-8.
- `server/tests/unit/src/content_studio/llm/providers/test_chatgpt.py`.

### Modificar

- `server/src/content_studio/llm/providers/registry.py` — `chatgpt`.
- `server/src/content_studio/llm/task_main.py` — `llm_not_eligible: 38`.
- `server/src/content_studio/messages/{es,en,pt}.json` — `error.llm_not_eligible`.
- `server/tests/unit/src/content_studio/llm/chatgpt/fake_openai.py` — `/v1/responses` y `/v1/models`.
  - Verify: `uv run pytest server/tests/unit/src/content_studio/llm -q`
