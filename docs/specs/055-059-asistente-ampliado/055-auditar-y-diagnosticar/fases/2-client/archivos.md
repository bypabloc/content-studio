# Spec 055, fase 2: archivos

### Crear

- `client/src/features/narration/ScriptAudit.tsx`, `client/src/features/queue/JobDiagnosis.tsx` y sus tests espejo.
  - Verify: `bun run --cwd client test`
- `tests/e2e/narration/happy-script-audit.e2e.ts`, `tests/e2e/queue/happy-job-diagnose.e2e.ts` y sus respuestas en `tests/e2e/_api/`.
  - Verify: `python -m devtools test-runner --type=e2e`

### Modificar

- `NarrationPage.tsx`, `JobRow.tsx`, `useAssistant.ts` (`TASK_GROUPS`), `ProviderTasks.tsx` (`GROUP_LABELS`), `messages/{es,en,pt}.json`.
