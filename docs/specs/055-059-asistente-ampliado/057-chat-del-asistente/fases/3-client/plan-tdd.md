# Spec 057, fase 3: client

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `NN-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-NN/` o `tmp/spec-NN/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: la sección Asistente. **AC**: AC-6, AC-7.

## Ciclos TDD

#### Ciclo C6: conversación [AC-6]

- **RED**: `client/tests/unit/src/features/chat/ChatPage.test.tsx`; e2e `happy-chat`.
- **GREEN**: `features/chat/` (`ChatPage`, `ChatList`, `ChatThread`, `ChatComposer`, `useChats`); línea en `app/nav.ts` y su ruta.

#### Ciclo C7: acciones [AC-7]

- **RED**: `client/tests/unit/src/features/chat/ChatAction.test.tsx`; e2e `happy-chat-action`.
- **GREEN**: `features/chat/ChatAction.tsx`; desde `JobDiagnosis` (spec 055), «Seguir en el chat» crea una conversación con el trabajo como contexto.

## Matriz e2e

| Archivo | Recorre | AC |
| :--- | :--- | :--- |
| `tests/e2e/assistant/happy-chat.e2e.ts` | new chat, send a message, read the reply | AC-6 |
| `tests/e2e/assistant/happy-chat-action.e2e.ts` | run a proposed action, see it queued | AC-7 |
