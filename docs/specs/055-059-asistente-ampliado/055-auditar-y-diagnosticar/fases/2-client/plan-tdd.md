# Spec 055, fase 2: client

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `NN-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-NN/` o `tmp/spec-NN/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: «Auditar con IA» en Narración, «Diagnosticar» en la cola y el grupo `general` en Ajustes. **AC**: AC-4, AC-5. **Depende de**: F1.

## Ciclos TDD

#### Ciclo C5: `ScriptAudit` [AC-4]

- **RED**: `client/tests/unit/src/features/narration/ScriptAudit.test.tsx` (muestra nota, resumen y hallazgos) y `tests/e2e/narration/happy-script-audit.e2e.ts`.
- **GREEN**: `features/narration/ScriptAudit.tsx` con `useAssistantTask('llm.script_audit')`, en `NarrationPage` junto a `ScriptReview`.

#### Ciclo C6: `JobDiagnosis` [AC-5]

- **RED**: `client/tests/unit/src/features/queue/JobDiagnosis.test.tsx` y `tests/e2e/queue/happy-job-diagnose.e2e.ts`.
- **GREEN**: `features/queue/JobDiagnosis.tsx` (botón `UIIconButton` y `UIDialog`), en `JobRow` para `error`; `TASK_GROUPS` y `GROUP_LABELS` suman `general`.

## Matriz e2e

| Archivo | Recorre | AC |
| :--- | :--- | :--- |
| `tests/e2e/narration/happy-script-audit.e2e.ts` | write a script, click audit, see the score and findings | AC-4 |
| `tests/e2e/queue/happy-job-diagnose.e2e.ts` | open the queue with a failed job, click diagnose, read the cause | AC-5 |
