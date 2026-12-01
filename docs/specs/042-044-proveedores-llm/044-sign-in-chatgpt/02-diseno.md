# Spec 044: diseño

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `044-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-044/` o `tmp/spec-044/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Flujo

```mermaid
sequenceDiagram
    participant U as Usuario
    participant A as App (client)
    participant S as Server
    participant O as auth.openai.com
    A->>S: POST /llm/chatgpt/login [AC-6]
    S->>S: host id, PKCE, state, nonce; listener 127.0.0.1:1455 [AC-1]
    S-->>A: auth_url
    A->>U: openUrl(auth_url)
    U->>O: inicia sesión y aprueba el uso del plan
    O->>S: GET /auth/callback?code&state&client_id [AC-2]
    S->>O: POST /oauth/token (code_verifier)
    S->>S: valida ID token y scopes; guarda cifrado [AC-2, AC-3]
    A->>S: GET /llm/chatgpt/status: signed_in
```

## 2. CLI y API

| Superficie | Entrada | Salida | Errores |
| :--- | :--- | :--- | :--- |
| `POST /llm/chatgpt/login` | — | `{auth_url}` | `409 chatgpt_login_pending` si ya hay uno; `503 chatgpt_unavailable` sin DPAPI |
| `GET /llm/chatgpt/status` | — | `{state, email, plan, plan_usage}` | — |
| `DELETE /llm/chatgpt/login` | — | `{state: 'signed_out'}` | — |
| `uv run studio llm providers` | — | suma `chatgpt` con `logged_in` | — |

## 3. Datos y migración

Sin migración.

| Clave | Contenido |
| :--- | :--- |
| `llm.chatgpt.host_id` | `urn:uuid:…` (no es secreto) |
| `secret.chatgpt.account` | base64 de DPAPI sobre el JSON del registro: `client_id`, `subject`, `email`, `plan`, `id_token`, `access_token`, `refresh_token`, `expires_at`, `earliest_refresh_at`, `scopes`, `state` |
| `llm.model.chatgpt` | slug de `/v1/models` (`visibility == "list"`) o ausente para el primero |

## 4. Diseño por módulo

### 4.1 `server/src/content_studio/common/dpapi.py` (nuevo)

`protect(data) -> bytes`, `unprotect(blob) -> bytes`, `available() -> bool` con `ctypes` (`CryptProtectData` y `CryptUnprotectData`); lo mismo que `docs/research/oauth-redes-sociales/poc/token_store.py`.

### 4.2 `server/src/content_studio/llm/chatgpt/` (nuevo)

| Archivo | Contenido |
| :--- | :--- |
| `oauth.py` | Constantes (endpoints, `SCOPE`, `RESOURCE`, `AGENT_NAME`); `authorize_url(attempt, account)`; `Attempt` (verifier, state, nonce, redirect, 10 min); `Listener` (un `http.server` de un solo uso en un hilo, que vacía el cuerpo de la petición: hallazgo `WinError 10053` de la PoC de OAuth); `exchange`, `validate_id_token` (JWKS con caché de 1 h), `refresh(conn)`, `logout(conn)` |
| `store.py` | `load(conn)`, `save(conn, account)`, `clear_tokens(conn)`, `host_id(conn)`; `refreshing(conn)`: context manager con `BEGIN IMMEDIATE` |
| `login.py` | El intento en curso (uno por server) para las rutas: `start()`, `status()`, `cancel()` |

La página del callback responde HTML mínimo con `t('llm.chatgpt.callback_done', idioma)` (del `Accept-Language` del navegador).

### 4.3 `server/src/content_studio/llm/providers/chatgpt.py` (nuevo)

`ChatgptProvider(Provider)`: `send` toma el access (refresca si hace falta), arma el cuerpo de AC-5, lee el SSE con `urllib` línea por línea y junta los `response.output_text.delta`; mapea los errores de la tabla de `errors-and-recovery`. `status` lee el registro (sin red) y `models` llama `GET /v1/models` con caché de 10 min. `experimental = True`. Recurso `cpu`.

`EXIT_CODES` suma `llm_not_eligible: 38`.

### 4.4 `api/routes/llm_chatgpt.py` (nuevo) y client

- Una ruta aparte (`llm.py` ya va por unas 140 líneas tras la 043).
- `client/src/features/assistant/ChatgptCard.tsx`: botón «Continue with ChatGPT» con el logo según las guías, `openUrl(auth_url)`, sondeo de `/llm/chatgpt/status` cada 2 s mientras `pending` (máx. 10 min), `UIStatusBadge` «Experimental», cuenta y plan, «Cerrar sesión».
- `ProviderTasks` ofrece `chatgpt` solo con `signed_in` y `plan_usage`.

## 5. Textos

| Clave en `messages/{es,en,pt}.json` | Texto en es |
| :--- | :--- |
| `llm.chatgpt.title` | ChatGPT (con tu cuenta) |
| `llm.chatgpt.continue` | Continue with ChatGPT (marca de OpenAI, igual en los tres) |
| `llm.chatgpt.experimental` | Experimental |
| `llm.chatgpt.pending` | Termina el inicio de sesión en tu navegador… |
| `llm.chatgpt.signed_in` | Sesión iniciada como {email} · plan {plan} |
| `llm.chatgpt.no_plan_usage` | Iniciaste sesión, pero no aprobaste usar tu plan. Vuelve a iniciar sesión y apruébalo. |
| `llm.chatgpt.expired` | La sesión venció. Vuelve a iniciar sesión. |
| `llm.chatgpt.sign_out` | Cerrar sesión |
| `llm.chatgpt.callback_done` | Listo: puedes cerrar esta pestaña y volver a Content Studio. |
| `error.llm_not_eligible` | Tu cuenta de ChatGPT no puede compartir el uso de su plan con esta app. |
| `error.chatgpt_login_pending` | Ya hay un inicio de sesión en curso. |
| `error.chatgpt_unavailable` | El inicio de sesión con ChatGPT solo funciona en Windows. |
