# Spec 043, fase 2: archivos

## client/src/features/assistant/

### Crear

- `client/src/features/assistant/ProviderTasks.tsx` — D-2.
- `client/src/features/assistant/ProviderCard.tsx` — D-3, D-5.

### Modificar

- `client/src/features/assistant/useAssistant.ts` — `useProviders`, `providerReady`, `assistantReady` con grupo.
- `client/src/features/assistant/AssistantSettings.tsx` — las secciones nuevas.
- `client/src/features/assistant/AssistantButton.tsx` — prop `group` (D-4).
- Las pantallas que usan `AssistantButton` (Narración, Música, `features/subtitles/AssistantTools.tsx`, Biblioteca) — pasan su grupo.
- `server/src/content_studio/messages/es.json`, `en.json`, `pt.json` — los textos de 02 §5.
  - Verify: `bun run --cwd client test` y `python -m devtools test-runner --type=i18n,ui-structure`

## tests/

### Crear

- `client/tests/unit/src/features/assistant/ProviderCard.test.tsx`, `tests/e2e/_api/llm/providers.json` y los tres e2e de la matriz.

### Modificar

- `client/tests/unit/src/features/assistant/AssistantSettings.test.tsx`, `AssistantButton.test.tsx`, `useAssistant.test.ts`, `tests/e2e/support/llm.ts` (responde `/llm/providers`).
