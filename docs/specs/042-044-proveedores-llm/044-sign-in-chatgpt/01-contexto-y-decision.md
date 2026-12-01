# Spec 044: contexto y decisión

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `044-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-044/` o `tmp/spec-044/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Precondición

```bash
git log origin/dev --merges --oneline | grep -q 'feature/043-proveedores-ui' || echo FALLA
git cat-file -e origin/dev:client/src/features/assistant/ProviderCard.tsx || echo FALLA
```

## 2. Contexto

Tras la 043, ChatGPT solo está disponible por Codex CLI, que OpenAI no permite en servicios comerciales u hospedados. OpenAI publica una vía para apps open source y locales: el usuario inicia sesión con su cuenta, aprueba compartir el uso de su plan y la app llama a la Responses API con ese token ([investigación §2.1](../../../research/suscripciones-ia/README.md)).

### Términos

| Término | Significado | En el código |
| :--- | :--- | :--- |
| Registro | La autorización que el usuario da a esta app en su cuenta; tiene un `client_id` emitido (`oaiapp_…`) | `account['client_id']` |
| Host | Esta instalación de la app; tiene un `ext_agent_host_id` estable | `llm.chatgpt.host_id` |
| Uso del plan | El permiso `chatgpt.tokens.use.direct` | `scope` del token |

### Hallazgos de la exploración

- **El authorize acepta el registro dinámico.** Con `dynamic_agent_client`, `agent_name_hint`, `ext_agent_host_id` (`urn:uuid:…`), PKCE S256 y `state`/`nonce` de 32 caracteres: 302 a `auth.openai.com/log-in`. Con `state=probe`, sin `agent_name_hint` o sin `scope`: 400 `invalid_authorize_request` sin detalle (medido el 2026-12-01, PoC `siwc.*`).
- **OIDC publica authorize, token y revocación, y solo S256** (PoC `siwc.discovery`).
- **El `client_id` emitido llega en el callback**, no en la respuesta del token; el canje usa ese, no `dynamic_agent_client` (doc `sign-in.md` §3).
- **Access de 1 h y refresh de 30 días que rota**; `invalid_grant`, `refresh_token_reused` y compañía obligan a reautorizar (doc `token-reference`, `errors-and-recovery`).
- **La Responses API exige `store: false` y `stream: true`**, no admite `temperature` ni mensajes `system` (van en `instructions`), y responde `subscription_sharing_usage_limit_exceeded` (429) al agotar la cuota (doc `preview-limitations`).
- **El login real no se probó**: la ventana de la PoC venció sin callback (`docs/process/PENDING/suscripciones-siwc-login.md`).
- **Ya hay `cryptography`** en `server/pyproject.toml` (`lan/cert.py`) y `secret.*` está bloqueado en `/settings` (`api/routes/settings.py`, `_reject_secret`).

## 3. Solución

- `llm/chatgpt/`: `oauth.py` (URL, callback, canje, ID token, refresh y logout), `store.py` (registro cifrado) y `common/dpapi.py`.
- `llm/providers/chatgpt.py`: el transporte por la Responses API, registrado en `PROVIDERS`.
- Rutas `/llm/chatgpt/login|status` y una tarjeta en Ajustes > Asistente.

Cada decisión pasó la escalera de plan-format.md §0:

- **D-1** — es el flujo que OpenAI documenta para este caso; no hay otro sin aprobación de socio.
- **D-2** — la doc acepta `urn:uuid`; un JWK thumbprint obligaría a guardar una clave privada que OpenAI no verifica. Se descarta.
- **D-3** — el server ya corre en `127.0.0.1` y es quien canjea; un listener en Tauri (Rust) duplicaría el canje. Se descarta un esquema `content-studio://`: OpenAI pide loopback HTTP.
- **D-4** — sin validar la firma, un callback falsificado podría inyectar otra cuenta. `cryptography` ya está; se descarta `PyJWT` (dependencia nueva).
- **D-5** — DPAPI cifra por usuario de Windows y la PoC de OAuth lo probó con 20 000 bytes; el Administrador de credenciales falla sobre 2 560 bytes (error 1783). Se descarta guardar en claro como el token de Hugging Face: este da acceso a la cuenta.
- **D-6** — las tareas corren en procesos distintos y un refresh doble invalida la familia. Se descarta un lock de hilo: no cruza procesos.
- **D-7** — la doc no confirma `text.format`; el reintento sin él conserva la validación propia. Se descarta no mandarlo nunca: si funciona, ahorra reintentos.
- **D-8** — lo pidió el usuario; un campo del registro de la 042.

## 4. Fuera de alcance

- Varias cuentas de ChatGPT a la vez (selector de cuentas): una sola cuenta por instalación; ficha `docs/process/02-next/chatgpt-varias-cuentas.md`.
- Validar la elegibilidad de una app gratuita con OpenAI (formulario): lo hace el usuario; ficha en `WARNING/`.
- Imágenes, audio, herramientas y `previous_response_id`: la preview no los admite.
- Mostrar la cuota restante (`02-next/03-llm-cuota-visible.md`).

## 5. Criterios de aceptación

- **AC-1**: WHEN se pide la URL de autorización por primera vez THEN lleva `client_id=dynamic_agent_client`, `agent_name_hint=Content Studio`, el `ext_agent_host_id` persistido, `response_type=code`, `redirect_uri=http://127.0.0.1:<puerto>/auth/callback`, los seis scopes, `resource`, `state` y `nonce` de al menos 32 caracteres y `code_challenge` S256; con un registro previo, su `client_id` y sin `agent_name_hint`.
- **AC-2**: WHEN llega el callback THEN se valida `state` (distinto: rechazo), `error=access_denied` termina sin canjear, se toma el `client_id` emitido, se canjea con `code_verifier` y el mismo `redirect_uri`, y se valida el ID token (firma, `iss`, `aud`, `exp`, `nonce`); sin `chatgpt.tokens.use.direct` queda «sesión iniciada sin uso del plan».
- **AC-3**: WHEN se guarda el registro THEN `secret.chatgpt.account` es un blob DPAPI (no contiene el token en claro) que solo este usuario de Windows descifra; `GET /settings/secret.chatgpt.account` da 403.
- **AC-4**: WHEN el access vence en menos de 5 min THEN un solo proceso refresca (otro que llega a la vez usa el par nuevo), se guarda el par rotado antes de usarlo, y un `invalid_grant` o `refresh_token_reused` deja la cuenta como «sesión vencida»; el logout revoca el refresh, borra los tokens y conserva `client_id` y host id.
- **AC-5**: WHEN una tarea corre con `chatgpt` THEN se manda `POST /v1/responses` con `store: false`, `stream: true`, `instructions` y `text.format` estricto; el texto sale de `response.output_text.delta` hasta `response.completed`; `unsupported_capability` sobre `text` reintenta sin formato; `usage_limit_exceeded` da `llm_quota_exceeded`, `user_not_eligible` da `llm_not_eligible` y sin cuenta, `llm_not_logged_in`.
- **AC-6**: WHEN el client llama `POST /llm/chatgpt/login` THEN recibe `auth_url` y el server escucha el callback; `GET /llm/chatgpt/status` dice `signed_out`, `pending`, `signed_in` (con correo y plan) o `expired`; `DELETE /llm/chatgpt/login` cierra la sesión.
- **AC-7**: WHEN se abre Ajustes > Asistente THEN la tarjeta de ChatGPT muestra «Continue with ChatGPT» (abre el navegador) o la cuenta con «Cerrar sesión», el distintivo «Experimental», y `chatgpt` aparece en «Proveedor por tarea» solo con la sesión iniciada y el uso del plan aprobado.
- **AC-8**: WHEN se corre la verificación integral THEN las seis tareas terminan en `done` con `local`, `claude`, `codex`, `agy` y, si el usuario completó el login, `chatgpt`.

## 6. Debe sonar / no debe sonar

No aplica.
