# Spec 047, fase 2: client

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../process/WARNING/README.md) (ficha `047-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-047/` o `tmp/spec-047/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: «Sugerir tramos» en Importar. **AC**: AC-6. **Depende de**: fase 1.

## Ciclos TDD

#### Ciclo C5: sugerir y elegir un tramo [AC-6]

- **RED**: `client/tests/unit/src/features/recording/ImportReference.test.tsx` (con la API simulada: pulsar «Sugerir tramos», esperar el trabajo y elegir un tramo fija los campos) y `client/tests/unit/src/features/recording/useTakes.test.ts` (`useSuggestSpans`).
- **GREEN**: `useSuggestSpans` en `useTakes.ts` (encola `transcribe`, espera con `waitForJob` y pide `/voices/import/suggest`) y la lista de tramos en `ImportReference.tsx`. Verify: `bun run --cwd client test`.

## Matriz e2e

| Archivo | Recorre | AC |
| :--- | :--- | :--- |
| `tests/e2e/voices/happy-import-suggest.e2e.ts` | Open My voices, import, pick a file, suggest spans, choose the first span, check the start and end fields | AC-6 |
