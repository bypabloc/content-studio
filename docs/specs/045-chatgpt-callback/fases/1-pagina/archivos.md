# Spec 045, fase 1: archivos

### Crear

- `server/src/content_studio/llm/chatgpt/page.py` y `server/tests/unit/src/content_studio/llm/chatgpt/test_page.py`.

### Modificar

- `server/src/content_studio/llm/chatgpt/oauth.py` (`Listener`), `login.py` y `api/routes/llm_chatgpt.py`.
- `client/src/features/assistant/ChatgptCard.tsx` y `server/src/content_studio/messages/{es,en,pt}.json`.
- Tests: `test_oauth.py`, `test_login.py`, `test_llm_chatgpt.py` y `ChatgptCard.test.tsx`.
  - Verify: `uv run pytest server/tests/unit/src/content_studio/llm server/tests/unit/src/content_studio/api -q` y `bun run --cwd client test -- assistant`
