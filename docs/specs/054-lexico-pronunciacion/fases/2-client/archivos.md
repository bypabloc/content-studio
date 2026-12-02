# Spec 054, fase 2: archivos

| Acción | Archivo | Verify |
| :--- | :--- | :--- |
| Crear | `client/src/features/settings/LexiconSettings.tsx` y su test | `bun run --cwd client test` |
| Modificar | `client/src/features/settings/SettingsPage.tsx` | ídem |
| Modificar | `server/src/content_studio/messages/{es,en,pt}.json` | `test-runner --type=i18n` |
| Crear | `tests/e2e/settings/happy-lexicon.e2e.ts` | `test-runner --type=e2e` |
