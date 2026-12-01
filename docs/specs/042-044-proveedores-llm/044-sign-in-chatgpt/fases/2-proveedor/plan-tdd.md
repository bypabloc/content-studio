# Spec 044, fase 2: proveedor

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `044-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-044/` o `tmp/spec-044/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: las tareas del asistente corren con el plan de ChatGPT por la Responses API. **AC**: AC-5. **Depende de**: fase 1.

## Ciclos TDD

#### Ciclo C4: transporte por la Responses API [AC-5]

- **RED**: `server/tests/unit/src/content_studio/llm/providers/test_chatgpt.py` contra `fake_openai.py` (que también sirve `/v1/responses` en SSE y `/v1/models`)
  - `test_ac5_request_body`: `store: false`, `stream: true`, `instructions` con los `system`, `input` sin mensajes `system`, `text.format` `json_schema` estricto y el `model` elegido; sin `temperature`.
  - `test_ac5_joins_output_text_deltas` hasta `response.completed`.
  - `test_ac5_retries_without_format`: `subscription_sharing_unsupported_capability` con `param` `text` da un segundo pedido sin `text`.
  - `test_ac5_error_codes`: 429 `usage_limit_exceeded` da `llm_quota_exceeded`; `user_not_eligible`, `llm_not_eligible`; sin cuenta, `llm_not_logged_in`; `response.failed`, `llm_provider_failed`.
  - `test_ac5_registered`: `chatgpt` está en `PROVIDERS` con `experimental: true` y recurso `cpu`.
- **GREEN**: `llm/providers/chatgpt.py`, `registry.py`, `task_main.EXIT_CODES` y `error.llm_not_eligible`. Verify: `uv run pytest server/tests/unit/src/content_studio/llm -q`.
- **REFACTOR**: ninguno.

## Matriz e2e

No aplica.
