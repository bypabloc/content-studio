# Spec 058, fase 2: varias cuentas de ChatGPT

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `NN-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-NN/` o `tmp/spec-NN/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**AC**: AC-4, AC-5.

## Ciclos TDD

#### Ciclo C4: `store` [AC-4]

- **RED**: `test_store.py::test_ac4_login_guarda_la_anterior`, `test_ac4_switch_y_forget`.
- **GREEN**: `store.saved`, `store.keep_previous`, `store.switch`, `store.forget`; `oauth.complete` llama a `keep_previous` antes de guardar una cuenta de otro `subject`; `login.start(..., new_account=True)` no reusa el registro activo.

#### Ciclo C5: rutas y tarjeta [AC-5]

- **RED**: `test_llm_chatgpt.py::test_ac5_cuentas`; e2e `tests/e2e/settings/happy-chatgpt-accounts.e2e.ts`.
- **GREEN**: `GET /llm/chatgpt/accounts`, `POST /llm/chatgpt/accounts/{subject}/activate`, `DELETE /llm/chatgpt/accounts/{subject}`, `POST /llm/chatgpt/login?new_account=true`; `ChatgptAccounts.tsx` en `ChatgptCard`.

## Matriz e2e

| Archivo | Recorre | AC |
| :--- | :--- | :--- |
| `tests/e2e/settings/happy-chatgpt-accounts.e2e.ts` | see two accounts, activate the other | AC-5 |
