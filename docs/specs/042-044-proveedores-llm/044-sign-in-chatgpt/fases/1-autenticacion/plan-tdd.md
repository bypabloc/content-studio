# Spec 044, fase 1: autenticación

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `044-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-044/` o `tmp/spec-044/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: iniciar sesión, guardar el registro cifrado, refrescar y cerrar sesión contra un servidor OAuth falso. **AC**: AC-1, AC-2, AC-3, AC-4. **Depende de**: la 043 en `dev`.

Los tests levantan `server/tests/unit/src/content_studio/llm/chatgpt/fake_openai.py`: un authorize que redirige al callback con `client_id=oaiapp_test`, token con PKCE y rotación, JWKS con una clave RSA del test y revocación.

## Ciclos TDD

#### Ciclo C1: host id y URL de autorización [AC-1]

- **RED**: `server/tests/unit/src/content_studio/llm/chatgpt/test_oauth.py`
  - `test_ac1_first_registration_url`: los parámetros de AC-1; `state` y `nonce` de 32 o más; `code_challenge` = S256 del verifier (vector de RFC 7636 en un doctest).
  - `test_ac1_reauthorization_url`: con un registro previo, su `client_id`, `id_token_hint` y sin `agent_name_hint`.
  - `test_ac1_host_id_is_stable`: dos llamadas a `store.host_id` dan el mismo `urn:uuid:`.
- **GREEN**: `llm/chatgpt/oauth.py` (la URL) y `store.host_id`. Verify: `uv run pytest server/tests/unit/src/content_studio/llm/chatgpt -q`.
- **REFACTOR**: ninguno.

#### Ciclo C2: callback, canje, ID token y registro cifrado [AC-2, AC-3]

- **RED**: `test_oauth.py` y `server/tests/unit/src/content_studio/llm/chatgpt/test_store.py`
  - `test_ac2_full_login_with_fake_server`: el listener recibe el callback, canjea con el `client_id` emitido y guarda la cuenta.
  - `test_ac2_rejects_wrong_state`, `test_ac2_access_denied_stops`, `test_ac2_bad_signature_rejected`, `test_ac2_wrong_nonce_rejected`, `test_ac2_without_plan_scope` (`plan_usage: false`).
  - `test_ac3_account_is_encrypted`: el valor de `secret.chatgpt.account` no contiene el access token y `load` lo recupera (en Windows; `skipif` fuera).
  - `test_ac3_settings_route_refuses_secret`: `GET /settings/secret.chatgpt.account` da 403.
- **GREEN**: `common/dpapi.py`, `llm/chatgpt/store.py` y el resto de `oauth.py`. Verify: `uv run pytest server/tests/unit/src/content_studio/llm/chatgpt server/tests/unit/src/content_studio/common -q`.
- **REFACTOR**: ninguno.

#### Ciclo C3: refresh y logout [AC-4]

- **RED**: `test_oauth.py`
  - `test_ac4_refresh_when_close_to_expiry` y `test_ac4_refresh_saves_before_use` (el par nuevo está en la base antes de devolver el access).
  - `test_ac4_two_processes_refresh_once`: dos procesos (`multiprocessing`) con la misma base piden el access a la vez y el servidor falso ve un solo refresh.
  - `test_ac4_reused_refresh_expires_account`: `refresh_token_reused` deja `state: expired`.
  - `test_ac4_logout_revokes_and_keeps_client`.
- **GREEN**: `oauth.refresh`, `oauth.logout` y `store.refreshing`. Verify: `uv run pytest server/tests/unit/src/content_studio/llm/chatgpt -q`.
- **REFACTOR**: ninguno.

## Matriz e2e

No aplica.
