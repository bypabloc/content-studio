# Spec 044: Sign in with ChatGPT como proveedor experimental del asistente

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `044-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-044/` o `tmp/spec-044/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

| Campo | Valor |
| :--- | :--- |
| Tipo | feature |
| Escala | Large (11+ archivos) |
| Rama | `feature/044-sign-in-chatgpt` desde `origin/dev`, en `../content-studio-worktrees/044-sign-in-chatgpt/` |
| Depende de | `042-proveedores-server` y `043-proveedores-ui` (Precondición de 01) |
| Origen | Pedido del usuario (2026-12-01: «sí, experimental») · [investigación §2.1](../../../research/suscripciones-ia/README.md) |

## Objetivo

Que el usuario inicie sesión con su cuenta de ChatGPT desde la app («Continue with ChatGPT») y que las tareas del asistente usen su plan por la Responses API, el camino oficial de OpenAI para apps open source y locales, sin depender de Codex CLI. Es la última spec del lote: además hace la verificación integral de los cinco proveedores y borra la carpeta del lote.

## Cuándo leer cada archivo

| Archivo | Qué trae | Cuándo leer |
| :--- | :--- | :--- |
| [01-contexto-y-decision.md](01-contexto-y-decision.md) | Lo medido en la PoC, D-n, AC | Primero |
| [02-diseno.md](02-diseno.md) | OAuth, almacenamiento, Responses API, API y UI | Antes de la primera fase |
| [fases/1-autenticacion/](fases/1-autenticacion/plan-tdd.md) | Host ID, PKCE, callback, ID token, tokens cifrados, refresh y logout | Fase 1 |
| [fases/2-proveedor/](fases/2-proveedor/plan-tdd.md) | El transporte por la Responses API | Fase 2 |
| [fases/3-api-y-ui/](fases/3-api-y-ui/plan-tdd.md) | Rutas de login y la tarjeta de ChatGPT | Fase 3 |
| [03-verificacion-final.md](03-verificacion-final.md) | Verificación integral del lote y cierre | Con los commits hechos |

## Estado por fase

| Fase | Qué | Ciclos | AC | Commit | Estado |
| :--- | :--- | :--- | :--- | :--- | :--- |
| F1 | [Autenticación](fases/1-autenticacion/plan-tdd.md) | C1, C2, C3 | AC-1, AC-2, AC-3, AC-4 | - | PEN |
| F2 | [Proveedor](fases/2-proveedor/plan-tdd.md) | C4 | AC-5 | - | PEN |
| F3 | [API y UI](fases/3-api-y-ui/plan-tdd.md) | C5, C6 | AC-6, AC-7 | - | PEN |
| FV | [Verificación final e integral](03-verificacion-final.md) | - | todos, AC-8 | - | PEN |

## Decisiones cerradas (no reabrir)

1. **D-1**: flujo «token sharing» para apps open source: `client_id=dynamic_agent_client` y `agent_name_hint=Content Studio` en el primer registro, el `client_id` emitido en adelante; sin client secret (doc de OpenAI; PoC `siwc.authorize_reachable`).
2. **D-2**: `ext_agent_host_id` = `urn:uuid:<uuid4>` creado una vez por instalación en `llm.chatgpt.host_id` (agente; doc «accepted formats»).
3. **D-3**: el listener del callback vive en el server, en `127.0.0.1:1455` (otro puerto libre en una reautorización), un solo uso y 10 min de tope; el client abre la URL con `openUrl` (agente).
4. **D-4**: el ID token se valida con `cryptography` (RS256 contra el JWKS de OpenAI): firma, `iss`, `aud`, `exp` y `nonce`; sin `chatgpt.tokens.use.direct` en los scopes no se habilita el plan (agente; ya es dependencia).
5. **D-5**: el registro (client_id, host id, tokens, sub, plan y correo para mostrarlo) se guarda cifrado con DPAPI en `secret.chatgpt.account`; `secret.*` ya no sale por `/settings` (agente; PoC `dpapi_ida_y_vuelta` de la investigación de OAuth).
6. **D-6**: el refresh se serializa entre procesos con `BEGIN IMMEDIATE` sobre la base y guarda el par nuevo antes de usar el access (agente; doc: el refresh rota).
7. **D-7**: el transporte manda `store: false`, `stream: true`, `instructions` con los `system` y `text.format` `json_schema` estricto; si la preview lo rechaza (`subscription_sharing_unsupported_capability` con `param` `text`), reintenta sin `text.format` y la validación propia decide (agente; pendiente de la PoC con login).
8. **D-8**: el proveedor se llama `chatgpt`, lleva `experimental: true` y la UI lo marca «Experimental» (usuario, 2026-12-01).

## Reglas críticas

- Solo lo que piden los AC.
- Nunca un token en un log, en `params.json`, en una respuesta de la API ni en un mensaje de error.
- El botón dice «Continue with ChatGPT» y sigue las [UI/UX Guidelines](https://developers.openai.com/siwc/ui-ux-guidelines) de OpenAI.
- Los tests nunca llaman a `auth.openai.com` ni a `api.openai.com`: un servidor OAuth y una Responses API falsos en `127.0.0.1` (como `mock_provider.py` de la investigación de OAuth).
- Fuente en 300 líneas; tests en 800; `cryptography` se importa dentro de funciones.

## Matriz de verificación

| AC | Fase | Ciclo | Test | Verificación real |
| :--- | :--- | :--- | :--- | :--- |
| AC-1 | F1 | C1 | `server/tests/unit/src/content_studio/llm/chatgpt/test_oauth.py::test_ac1_*` | URL real redirige a `/log-in` (302) |
| AC-2 | F1 | C2 | `.../test_oauth.py::test_ac2_*` | login real del usuario |
| AC-3 | F1 | C2 | `.../test_store.py::test_ac3_*` | el registro en la base no es texto plano |
| AC-4 | F1 | C3 | `.../test_oauth.py::test_ac4_*` | refresh real (rota) |
| AC-5 | F2 | C4 | `server/tests/unit/src/content_studio/llm/providers/test_chatgpt.py::test_ac5_*` | las seis tareas con `chatgpt` |
| AC-6 | F3 | C5 | `server/tests/unit/src/content_studio/api/routes/test_llm_chatgpt.py::test_ac6_*` | login desde la app |
| AC-7 | F3 | C6 | `client/tests/unit/src/features/assistant/ChatgptCard.test.tsx::AC-7` | e2e y `app-check` |
| AC-8 | FV | - | - | Verificación integral (03 §2) |

## WARNING y PENDING

- WARNING: `044-sign-in-chatgpt-experimental.md` (preview de OpenAI; elegibilidad de apps gratuitas sin confirmar).
- PENDING: se cierra `suscripciones-siwc-login.md` si el login real se hace en la verificación; si no, queda con lo que falte.
