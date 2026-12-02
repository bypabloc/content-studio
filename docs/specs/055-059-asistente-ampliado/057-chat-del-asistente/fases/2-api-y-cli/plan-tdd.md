# Spec 057, fase 2: API y CLI

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `NN-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-NN/` o `tmp/spec-NN/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: rutas y `studio llm chat`. **AC**: AC-4, AC-5.

## Ciclos TDD

#### Ciclo C4: rutas [AC-4]

- **RED**: `server/tests/unit/src/content_studio/api/routes/test_llm_chats.py::test_ac4_mensaje_encola`, `test_ac4_accion_encola_y_409`.
- **GREEN**: `api/routes/llm_chats.py` registrado en `api/app.py`; `gen:api` para `schema.d.ts`.

#### Ciclo C5: CLI [AC-5]

- **RED**: `test_llm.py::test_ac5_chat`.
- **GREEN**: `studio llm chat` en `cli/llm.py` (crea la conversación si no viene `--chat` y corre el turno aquí).

## Matriz e2e

No aplica.
