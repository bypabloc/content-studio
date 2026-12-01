# Spec 044, fase 3: archivos

### Crear

- `server/src/content_studio/api/routes/llm_chatgpt.py` y `server/src/content_studio/llm/chatgpt/login.py`.
- `client/src/features/assistant/ChatgptCard.tsx`.
- `server/tests/unit/src/content_studio/api/routes/test_llm_chatgpt.py`, `client/tests/unit/src/features/assistant/ChatgptCard.test.tsx`, `tests/e2e/_api/llm/chatgpt-status-*.json` y los dos e2e.

### Modificar

- El registro de rutas de la app (el módulo que hoy incluye `routes/llm.py`).
- `client/src/features/assistant/AssistantSettings.tsx`, `ProviderTasks.tsx` y `client/src/shared/api/schema.d.ts`.
- `server/src/content_studio/messages/{es,en,pt}.json` — los textos de 02 §5.
  - Verify: `bun run --cwd client test` y `python -m devtools test-runner --type=i18n,ui-structure,typecheck`
