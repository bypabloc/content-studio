# Spec 054, fase 2: client

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../process/WARNING/README.md) (ficha `054-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-054/` o `tmp/spec-054/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: editar el léxico en Ajustes. **AC**: AC-5. **Depende de**: fase 1.

## Ciclos TDD

#### Ciclo C4: «Pronunciación» [AC-5]

- **RED**: `client/tests/unit/src/features/settings/LexiconSettings.test.tsx`.
- **GREEN**: `client/src/features/settings/LexiconSettings.tsx` con `useSetting('narration.lexicon', {})`, y su lugar en `SettingsPage.tsx`.

## Matriz e2e

| Archivo | Recorre | AC |
| :--- | :--- | :--- |
| `tests/e2e/settings/happy-lexicon.e2e.ts` | Open Settings, add a word and its reading, check the PUT of narration.lexicon | AC-5 |
