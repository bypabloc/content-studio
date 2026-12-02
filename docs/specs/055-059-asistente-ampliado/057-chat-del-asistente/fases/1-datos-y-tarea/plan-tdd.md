# Spec 057, fase 1: datos y tarea

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `NN-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-NN/` o `tmp/spec-NN/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: guardar conversaciones y responder un turno. **AC**: AC-1, AC-2, AC-3.

## Ciclos TDD

#### Ciclo C1: `db/chats.py` y migración [AC-1]

- **RED**: `server/tests/unit/src/content_studio/db/test_chats.py::test_ac1_crud_en_orden`.
- **GREEN**: migración nueva en `db/schema.MIGRATIONS`; `db/chats.py` (`create`, `get`, `list_chats`, `append`, `update_action`, `delete`).

#### Ciclo C2: tarea `chat` [AC-2]

- **RED**: `test_chat.py::test_ac2_recorta_historial_y_agrega_respuesta`, `test_ac2_resuelve_contexto`.
- **GREEN**: `llm/tasks/chat.py` (`prepare`, `validate`, `run`, `finish`) y `llm/prompts/chat.md`; `GROUPS['chat'] = 'general'`.

#### Ciclo C3: acciones validadas [AC-3]

- **RED**: `test_chat.py::test_ac3_accion_invalida_reintenta`.
- **GREEN**: `chat.check` con `tools.build_job`.

## Matriz e2e

No aplica.
