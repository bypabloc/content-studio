# Spec 057: contexto y decisión

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `NN-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-NN/` o `tmp/spec-NN/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Precondición

```bash
git log origin/dev --merges --oneline | grep -q 'feature/056-crear-con-ia' || echo FALLA
git cat-file -e origin/dev:server/src/content_studio/llm/tasks/job_diagnose.py || echo FALLA
```

## 2. Contexto

El asistente solo responde a botones con una tarea fija. No hay dónde preguntar algo libre («¿qué estilo de música va con este guion?», «¿por qué este audio sale bajo?») ni forma de pedir «narra esto y ponle música» sin llenar dos formularios.

### Hallazgos de la exploración

- **Los proveedores ya aceptan varios turnos**: `base.split` junta el historial para los CLIs y `chatgpt.body` manda cada turno en `input` (la preview no guarda conversaciones: `store: false`, sin `previous_response_id`).
- **El MCP ya convierte una herramienta en un trabajo**: `mcp_server/tools.build_job(name, args)` con `resolve_input` (rutas que existen) y `ToolError`; las descripciones están en `mcp_server/catalog.TOOLS`.
- **Una tarea puede escribir en la base al terminar**: `publish.finish` con `CONTENT_STUDIO_DB`.
- **`POST /jobs` encola con validación** (`jobs.queue.enqueue`, `InvalidJob`).
- **Las migraciones son una lista de SQL** (`db/schema.MIGRATIONS`).

## 3. Solución

- **D-1: un turno = un trabajo** — reutiliza proveedores, candado de la GPU con el modelo local, logs y cancelar. Se descarta una ruta síncrona porque el modelo local necesita el worker y un CLI tarda decenas de segundos.
- **D-2: acciones en el JSON** — `client.ask` ya valida y reintenta; se descarta el function calling nativo porque solo existe en la Responses API y no se probó en la preview.
- **D-3: herramientas de contenido del MCP** — la misma lista cerrada que el MCP (spec 029, D-6). Se descarta permitir `studio_submit_job` libre en el chat: `build_job` ya lo limita a `MCP_KINDS`, se mantiene igual.
- **D-4: tabla `chats`** — una conversación es un registro; se descarta una tabla por mensaje (no se consulta por mensaje).
- **D-5: contexto por turno** — un trabajo cambia de estado y un ítem puede ganar transcripción.

## 4. Fuera de alcance

- Respuesta en streaming token a token (la cola informa al terminar).
- Encadenar acciones sin el usuario (un agente autónomo).
- Imágenes o archivos adjuntos (la preview de ChatGPT no los admite).

## 5. Criterios de aceptación

- **AC-1**: WHEN se crea, se agrega un mensaje, se lista y se borra una conversación THEN `db/chats` guarda título, contexto y mensajes en orden.
- **AC-2**: Given una conversación cuyo último mensaje es del usuario When corre `llm.chat` Then manda a lo sumo 20 mensajes y 24 000 caracteres, con el contexto resuelto, y agrega la respuesta del asistente.
- **AC-3**: WHEN la respuesta trae una acción THEN se guarda solo si `build_job` la acepta; una inválida hace reintentar con el error.
- **AC-4**: WHEN se llama `POST /llm/chats/{id}/messages` THEN se guarda el mensaje y se encola `llm.chat`; `POST /llm/chats/{id}/actions` encola la acción y la marca `queued` con su trabajo; una acción ya encolada da 409.
- **AC-5**: WHEN se corre `studio llm chat --text "…"` THEN imprime la respuesta y el id de la conversación; `--chat ID` sigue una existente.
- **AC-6**: WHEN el usuario escribe en la sección Asistente THEN ve su mensaje, «Pensando…» y la respuesta.
- **AC-7**: Given una respuesta con una acción When pulsa «Ejecutar» Then la acción pasa a «En la cola» con su trabajo.

## 6. Debe sonar / no debe sonar

No aplica (las acciones de narrar o música usan los servicios de siempre).
