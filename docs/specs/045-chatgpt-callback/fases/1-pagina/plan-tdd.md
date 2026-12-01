# Spec 045, fase 1: página y tarjeta

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../process/WARNING/README.md) (ficha `045-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-045/` o `tmp/spec-045/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: la página del callback por resultado y la tarjeta sin plan. **AC**: AC-1, AC-2, AC-3.

## Ciclos TDD

#### Ciclo C1: página de éxito [AC-1]

- **RED**: `server/tests/unit/src/content_studio/llm/chatgpt/test_page.py::test_ac1_success_page`.
- **GREEN**: `llm/chatgpt/page.py` y los textos `llm.chatgpt.callback.*`. Verify: `uv run pytest server/tests/unit/src/content_studio/llm/chatgpt -q`.
- **REFACTOR**: ninguno.

#### Ciclo C2: la página depende del canje [AC-2]

- **RED**: `test_page.py::test_ac2_error_page_escapes_the_code` y `test_oauth.py` (la página que recibe el navegador en cada rechazo).
- **GREEN**: `oauth.Listener(port, respond)`, `login.start(db, locale, on_change)` y la ruta. Verify: `uv run pytest server/tests/unit/src/content_studio/llm/chatgpt server/tests/unit/src/content_studio/api/routes/test_llm_chatgpt.py -q`.
- **REFACTOR**: ninguno.

#### Ciclo C3: tarjeta sin plan [AC-3]

- **RED**: `client/tests/unit/src/features/assistant/ChatgptCard.test.tsx` «AC-3: sin plan muestra solo la cuenta».
- **GREEN**: `ChatgptCard.tsx` y `llm.chatgpt.signed_in_no_plan`. Verify: `bun run --cwd client test -- ChatgptCard`.
- **REFACTOR**: ninguno.

## Matriz e2e

No aplica: la página la sirve el listener del server, fuera de la app.
