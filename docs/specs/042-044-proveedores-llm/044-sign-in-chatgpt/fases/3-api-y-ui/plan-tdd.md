# Spec 044, fase 3: API y UI

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `044-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-044/` o `tmp/spec-044/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: iniciar y cerrar sesión desde Ajustes y elegir `chatgpt` para una tarea. **AC**: AC-6, AC-7. **Depende de**: fase 2.

## Ciclos TDD

#### Ciclo C5: rutas de ChatGPT [AC-6]

- **RED**: `server/tests/unit/src/content_studio/api/routes/test_llm_chatgpt.py`
  - `test_ac6_login_returns_auth_url_and_listens`; `test_ac6_second_login_conflicts` (409); `test_ac6_status_states` (`signed_out`, `pending`, `signed_in` con correo y plan, `expired`); `test_ac6_logout`; ninguna respuesta trae un token.
- **GREEN**: `api/routes/llm_chatgpt.py`, `llm/chatgpt/login.py`, su registro en la app y `schema.d.ts`. Verify: `uv run pytest server/tests/unit/src/content_studio/api -q`.
- **REFACTOR**: ninguno.

#### Ciclo C6: tarjeta de ChatGPT [AC-7]

- **RED**: `client/tests/unit/src/features/assistant/ChatgptCard.test.tsx`
  - «AC-7: sin sesión, Continue with ChatGPT abre auth_url»; «AC-7: pending muestra el aviso y sondea»; «AC-7: signed_in muestra la cuenta, Experimental y Cerrar sesión»; «AC-7: chatgpt solo se ofrece en Proveedor por tarea con la sesión y el uso del plan».
- **GREEN**: `ChatgptCard.tsx`, `AssistantSettings.tsx` y `ProviderTasks.tsx`; textos. Verify: `bun run --cwd client test -- assistant`.
- **REFACTOR**: ninguno.

## Matriz e2e

| Archivo | Recorre | AC |
| :--- | :--- | :--- |
| `tests/e2e/settings/happy-chatgpt-sign-in.e2e.ts` | settings, Continue with ChatGPT (openUrl simulated), status goes pending then signed_in, ChatGPT appears in task providers | AC-6, AC-7 |
| `tests/e2e/settings/neg-chatgpt-no-plan-usage.e2e.ts` | signed_in without plan usage: notice shown, ChatGPT not offered | AC-7 |
