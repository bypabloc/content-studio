# Spec 058, fase 1: cuota

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `NN-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-NN/` o `tmp/spec-NN/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**AC**: AC-1, AC-2, AC-3.

## Ciclos TDD

#### Ciclo C1: Codex [AC-1]

- **RED**: `test_codex.py::test_ac1_status_trae_cuota` con un `app-server` falso.
- **GREEN**: `codex.quota(found)` y `('account/rateLimits/read', {})` en `_rpc`.

#### Ciclo C2: Claude [AC-2]

- **RED**: `test_claude.py::test_ac2_stream_json_guarda_cuota`.
- **GREEN**: `claude.command` con `stream-json --verbose`; `send` toma la línea `result` y guarda la cuota con `settings`.

#### Ciclo C3: ChatGPT y UI [AC-3]

- **RED**: `test_chatgpt.py::test_ac3_agotada_se_guarda`; `client/tests/unit/src/features/assistant/QuotaLine.test.tsx`; e2e `tests/e2e/settings/happy-quota.e2e.ts`.
- **GREEN**: `LlmProvider.quota`; `features/assistant/QuotaLine.tsx` en `ProviderCard` y `ChatgptCard`.

## Matriz e2e

| Archivo | Recorre | AC |
| :--- | :--- | :--- |
| `tests/e2e/settings/happy-quota.e2e.ts` | open assistant settings, read each quota | AC-3 |
