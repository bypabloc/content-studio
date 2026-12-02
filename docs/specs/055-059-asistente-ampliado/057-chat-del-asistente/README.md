# Spec 057-chat-del-asistente: chat del asistente con contexto y acciones

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `NN-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-NN/` o `tmp/spec-NN/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

| Campo | Valor |
| :--- | :--- |
| Tipo | feature |
| Escala | Large (11+ archivos) |
| Rama | `feature/057-chat-del-asistente` desde `origin/dev`, en `../content-studio-worktrees/057-chat-del-asistente/` |
| Depende de | 055 y 056 (`job_diagnose.context` y `library_tags.item_context`) |
| Origen | Pedido del usuario (lote 055–059) |

## Objetivo

Una sección «Asistente» con conversaciones guardadas: el usuario pregunta en lenguaje natural, puede adjuntar un trabajo, un archivo de la biblioteca o un texto, y el asistente responde y puede proponer acciones (narrar, música, transcribir, limpiar, convertir, motion) que el usuario ejecuta con un clic.

## Cuándo leer cada archivo

| Archivo | Qué trae | Cuándo leer |
| :--- | :--- | :--- |
| [01-contexto-y-decision.md](01-contexto-y-decision.md) | Hallazgos, D-n, AC | Primero |
| [02-diseno.md](02-diseno.md) | Tabla, API y flujo de un turno | Antes de F1 |
| [fases/1-datos-y-tarea/](fases/1-datos-y-tarea/plan-tdd.md) | Migración, `db/chats.py`, tarea `chat` | Fase 1 |
| [fases/2-api-y-cli/](fases/2-api-y-cli/plan-tdd.md) | Rutas y `studio llm chat` | Fase 2 |
| [fases/3-client/](fases/3-client/plan-tdd.md) | Sección Asistente | Fase 3 |
| [03-verificacion-final.md](03-verificacion-final.md) | Corridas reales | Al final |

## Estado por fase

| Fase | Qué | Ciclos | AC | Commit | Estado |
| :--- | :--- | :--- | :--- | :--- | :--- |
| F1 | [datos y tarea](fases/1-datos-y-tarea/plan-tdd.md) | C1–C3 | AC-1, AC-2, AC-3 | 9f9b48bb | IMP |
| F2 | [API y CLI](fases/2-api-y-cli/plan-tdd.md) | C4–C5 | AC-4, AC-5 | 040645cf | IMP |
| F3 | [client](fases/3-client/plan-tdd.md) | C6–C7 | AC-6, AC-7 | eac74aea | IMP |
| FV | [Verificación final](03-verificacion-final.md) | - | todos | cierre | IMP |

## Decisiones cerradas (no reabrir)

1. **D-1**: cada turno es un trabajo `llm.chat` de la cola, con el proveedor del grupo `general` (agente, 2026-12-02).
2. **D-2**: las acciones van en la respuesta JSON (`actions[]` con `tool` y `arguments` como texto JSON), no con function calling nativo: funciona con los cinco proveedores (agente).
3. **D-3**: las herramientas son las de contenido del MCP (`mcp_server/tools.build_job`) y una acción solo se encola cuando el usuario la ejecuta (agente).
4. **D-4**: tabla `chats` con los mensajes en JSON; se envían los últimos 20 mensajes o 24 000 caracteres (agente).
5. **D-5**: el contexto (trabajo, ítem o texto) se resuelve en cada turno con `job_diagnose.context` y `library_tags.item_context` (agente).

## Reglas críticas

- Ninguna acción corre sin el clic del usuario; una acción inválida no se ofrece.
- Migración que solo agrega; textos en los tres catálogos.

## Matriz de verificación

| AC | Fase | Ciclo | Test | Verificación real |
| :--- | :--- | :--- | :--- | :--- |
| AC-1 | F1 | C1 | `server/tests/unit/src/content_studio/db/test_chats.py::test_ac1_*` | solo pytest |
| AC-2 | F1 | C2 | `server/tests/unit/src/content_studio/llm/tasks/test_chat.py::test_ac2_*` | turno real |
| AC-3 | F1 | C3 | `test_chat.py::test_ac3_*` | turno real con una acción |
| AC-4 | F2 | C4 | `server/tests/unit/src/content_studio/api/routes/test_llm_chats.py::test_ac4_*` | API real |
| AC-5 | F2 | C5 | `server/tests/unit/src/content_studio/cli/test_llm.py::test_ac5_*` | `studio llm chat` |
| AC-6 | F3 | C6 | `tests/e2e/assistant/happy-chat.e2e.ts` | app-check |
| AC-7 | F3 | C7 | `tests/e2e/assistant/happy-chat-action.e2e.ts` | app-check |

## WARNING y PENDING

- WARNING: `057-chat-del-asistente.md`.
- PENDING: ninguna.
