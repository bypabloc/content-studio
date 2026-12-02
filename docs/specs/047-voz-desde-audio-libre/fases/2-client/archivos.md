# Spec 047, fase 2: archivos

| Acción | Archivo | Verify |
| :--- | :--- | :--- |
| Modificar | `client/src/features/recording/ImportReference.tsx` | `bun run --cwd client test` |
| Modificar | `client/src/features/recording/useTakes.ts` | ídem |
| Modificar | `client/tests/unit/src/features/recording/ImportReference.test.tsx` y `useTakes.test.ts` | ídem |
| Crear | `tests/e2e/voices/happy-import-suggest.e2e.ts` y su API en `tests/e2e/_api/voices/` | `python -m devtools test-runner --type=e2e` |
