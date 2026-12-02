# Spec 057: diseño

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `NN-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-NN/` o `tmp/spec-NN/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Flujo de un turno

```mermaid
flowchart TD
    A["POST /llm/chats/{id}/messages"] --> B["chats.append(user)"]
    B --> C["enqueue llm.chat {chat_id}"]
    C --> D["chat.run: contexto + historial + herramientas"]
    D -->|"ask con SCHEMA y check [AC-3]"| E["finish: chats.append(assistant, actions)"]
    E --> F["client: el trabajo termina y vuelve a pedir el chat [AC-6]"]
    F -->|"Ejecutar [AC-7]"| G["POST /llm/chats/{id}/actions → build_job → enqueue"]
```

## 2. API

| Superficie | Entrada | Salida | Errores |
| :--- | :--- | :--- | :--- |
| `GET /llm/chats` | — | `[{id, title, updated_at}]` | — |
| `POST /llm/chats` | `{title?, context?}` | el chat | 422 `invalid_chat_context` |
| `GET /llm/chats/{id}` | — | `{id, title, context, messages, created_at, updated_at}` | 404 `chat_not_found` |
| `DELETE /llm/chats/{id}` | — | 204 | 404 |
| `POST /llm/chats/{id}/messages` | `{content}` | `{chat, job}` | 404, 422 `invalid_text` |
| `POST /llm/chats/{id}/actions` | `{message, action}` | `{chat, job}` | 404 `chat_action_not_found`, 409 `chat_action_done`, 422 del servicio |
| `uv run studio llm chat --text T [--chat ID]` | | JSON con `chat_id` y `reply` | exit del trabajo |

## 3. Datos

```sql
CREATE TABLE chats (
    id INTEGER PRIMARY KEY, title TEXT NOT NULL, context TEXT, messages TEXT NOT NULL DEFAULT '[]',
    created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
```

Mensaje: `{role: user|assistant, content, at, job_id?, actions?: [{tool, arguments, status: proposed|queued, job_id?}]}`. Contexto: `{kind: text, text}`, `{kind: job, job_id}` o `{kind: item, item_id}`.

## 4. Schema de la respuesta

`{reply: string (1–4000), actions: [{tool: enum de ACTION_TOOLS, arguments: string}] (0–3)}`. `check` parsea `arguments` como objeto JSON y llama a `build_job`.

## 5. Textos

`nav.assistant`, `chat.*` (título, nuevo, vacío, escribir, enviar, pensando, borrar, acción ejecutar/en cola, contexto) en los tres catálogos.
