# Usar la suscripción de Claude, ChatGPT o Gemini desde Content Studio (diciembre de 2026)

Investigación del 2026-12-01. La pregunta: ¿puede la app de escritorio (Tauri con el server Python local) usar la **suscripción de consumidor** del usuario (Claude Pro/Max, ChatGPT Plus/Pro, Google AI Pro/Ultra) en vez de una API de pago por token?

**Cómo leer este documento**: las citas vienen de las páginas oficiales leídas el 2026-12-01; ninguna muestra fecha de actualización salvo donde se indica. Los términos de los tres proveedores cambiaron varias veces en 2026, así que antes de implementar se releen. Clasificación usada:

* **(a) Permitido**: lo dice la documentación oficial.
* **(b) Gris**: funciona, pero los términos no lo cubren con claridad o hay riesgo de suspensión.
* **(c) Prohibido o imposible**.

## 1. Resumen

| Proveedor | Mejor vía para esta app | Clase | Esfuerzo |
| :--- | :--- | :--- | :--- |
| **ChatGPT** | *Sign in with ChatGPT* para apps open source y locales: OAuth con PKCE y loopback, y la Responses API con el plan del usuario | (a), en preview | Medio: un cliente nuevo de la Responses API |
| **Claude** | Lanzar el binario oficial `claude` sin modificar (`claude -p --output-format stream-json`), con el login que el usuario hizo en Claude Code | (a) según la doc de cumplimiento, con matices | Bajo: un subproceso |
| **Gemini** | Lanzar Antigravity CLI sin modificar (`agy -p --output-format json`), con el login de la cuenta Google del usuario | (a) según sus términos | Bajo: un subproceso |
| Los tres | Vía inversa: el asistente del usuario (Claude Desktop, Claude Code, Codex, Antigravity) llama a Content Studio por MCP; ya existe `studio mcp` (spec 029) | (a) | Ya hecho |

**Lo que no se puede, con ninguno**: que la app lea, copie o reutilice el token OAuth de la suscripción (`~/.claude/.credentials.json`, `~/.codex/auth.json`, las credenciales de Antigravity) para llamar al backend por su cuenta. Los tres lo prohíben de forma explícita y hubo suspensiones de cuentas en 2026 (OpenCode, OpenClaw y otros).

## 2. ChatGPT (Plus/Pro)

### 2.1 Sign in with ChatGPT con «token sharing» para apps open source — (a), preview

Es la única vía oficial de los tres pensada justo para este caso. La portada dice: «Let users sign in with ChatGPT and use their ChatGPT plan for eligible AI requests in your app», y la sección para apps abiertas: «These docs explain ChatGPT plan usage for open-source and locally hosted apps» ([siwc](https://developers.openai.com/siwc), [token-sharing-open-source](https://developers.openai.com/siwc/token-sharing-open-source)).

* **Elegibilidad**: la doc cubre apps open source y alojadas localmente (Content Studio es ambas: repo público y server en `127.0.0.1`). Una app de pago o alojada en remoto pide el [formulario de interés](https://openai.com/form/sign-in-with-chatgpt-interest/). La página de [request-client-id](https://developers.openai.com/siwc/request-client-id) habla de «a select group of commercial partners» con lista de espera: **no está claro** si una app gratuita necesita aprobación. Se confirma con OpenAI antes de publicar.
* **OAuth**: sin client secret ni API key de socio. El primer inicio usa `client_id=dynamic_agent_client` y el ID emitido queda ligado al usuario. PKCE S256, `state` y `nonce` por intento, redirect loopback (ejemplo `http://127.0.0.1:1455/auth/callback`), `resource=https://api.openai.com/v1`, scopes `openid profile email offline_access resource.invoke chatgpt.tokens.use.direct` y un `ext_agent_host_id` estable por equipo. Endpoints en `https://auth.openai.com/.well-known/openid-configuration`.
* **Tokens**: access token de 3600 s; refresh token de 30 días que rota en cada renovación. Van al almacén seguro del sistema (Credential Manager en Windows), nunca a la base ni a `params.json`.
* **Inferencia**: `POST https://api.openai.com/v1/responses` con `Authorization: Bearer <token>`; `GET /v1/models` lista los modelos (filtrar `visibility == "list"`).
* **Cuota**: en Plus, «the five-hour usage limit is shared across all apps where they use their ChatGPT plan» (la misma bolsa que ChatGPT y Codex). Al agotarse, `response.failed` con `subscription_sharing_usage_limit_exceeded`.
* **Limitaciones de la preview** ([preview-limitations](https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations)): `store: false` y `stream: true` obligatorios; sin `previous_response_id`, `temperature`, `top_p` ni `metadata`; sin system messages (se usa `instructions`); sin generación de imágenes, file search, Code Interpreter, MCP alojado, audio, video ni Files API.
* **Privacidad**: la app recibe nombre, correo y foto; «Subscription sharing does not give the tool access to your ChatGPT conversations or memory» ([ayuda](https://help.openai.com/en/articles/20001410-sign-in-with-chatgpt)).

**Encaje con el asistente actual**: `llm/client.py` habla `/v1/chat/completions` con JSON schema contra `llama-server`. La Responses API es otro formato (eventos en streaming, `instructions`, `text.format` para la salida estructurada), así que hace falta un segundo cliente. Al tener dos productos (llama.cpp y ChatGPT), un Factory Method de proveedores ya se justifica (`codigo-python.md`).

### 2.2 `codex app-server` — (b) para una app distribuida

`codex app-server` (JSON-RPC por stdio) acepta `account/login/start` con `type: "chatgpt"`: «Codex owns the ChatGPT OAuth flow, persists tokens, and refreshes them automatically» ([app-server](https://learn.chatgpt.com/docs/app-server)). Pero la misma página dice: «App-server authentication has never been permitted for commercial or hosted services» y remite a Sign in with ChatGPT. Para uso personal funciona; para el instalador público, la vía es 2.1.

### 2.3 Conector MCP en ChatGPT — (c) en local

ChatGPT solo conecta servidores MCP remotos por HTTPS con OAuth 2.1; `localhost` no sirve ([ayuda](https://help.openai.com/en/articles/12584461-developer-mode-and-mcp-connectors), [Apps SDK](https://developers.openai.com/apps-sdk/build/auth)). Codex CLI, en cambio, sí usa `studio mcp` por stdio.

## 3. Claude (Pro/Max)

### 3.1 Lo prohibido — (c)

De [Legal and compliance](https://code.claude.com/docs/en/legal-and-compliance), sección «Authentication and credential use»:

* «OAuth authentication is intended exclusively for purchasers of Claude Free, Pro, Max, Ultra, Team, and Enterprise» para Claude Code y las apps de Anthropic.
* Los desarrolladores, también con el Agent SDK, «should use API key authentication through Claude Console or a supported cloud provider».
* «Anthropic does not permit third-party developers to offer Claude.ai login into their own applications», ni enrutar peticiones con credenciales de planes de sus usuarios, ni recopilar o intermediar credenciales de Claude.ai.

Esto descarta: un botón «Iniciar sesión con Claude» propio, el Agent SDK con OAuth, leer `~/.claude/.credentials.json` y embeber un `claude setup-token` (es para «CI y scripts» del propio usuario, [authentication](https://code.claude.com/docs/en/authentication)). No existe un programa «Sign in with Claude» equivalente al de OpenAI.

### 3.2 El binario oficial como subproceso — (a) con matices

La misma página, en «Can customers offer Claude Code in their products?»: «The Claude Code binary must not be modified», cada usuario se autentica con sus propias credenciales y nada impide «signing in to the unmodified Claude Code binary with their own Claude subscription», «including where a platform hosts Claude Code».

* **Cómo**: la app detecta `claude` en el PATH; si no hay sesión, le pide al usuario correr `claude` y hacer `/login` él mismo en su terminal. Luego lanza `claude -p "<prompt>" --output-format stream-json` (o `json`) con las herramientas apagadas y lee el resultado. La app nunca ve el token.
* **Historial de 2026**: Anthropic anunció para el 15 de junio separar el uso de `claude -p`, ACP y el Agent SDK en un crédito mensual aparte (20 USD en Pro, 100 o 200 en Max). El 16 de junio lo suspendió: estos usos «continue to work with Claude subscriptions exactly as they did before», con aviso previo ante cualquier cambio futuro ([Zed](https://zed.dev/blog/anthropic-subscription-changes)). Es la parte más inestable: puede volver.
* **Matiz**: la frontera entre «la app lanza el binario sin modificar» (permitido) y «la app ofrece login de Claude» (prohibido) depende de que el login lo haga el usuario dentro de Claude Code, no la app. La UI lo dice así: «usa tu Claude Code instalado».
* **Costo práctico**: cada llamada arranca un proceso Node (~1–3 s) y trae el system prompt de Claude Code (consume más cuota que una llamada pelada). Sirve para tareas puntuales (sugerencias de guion), no para algo interactivo de baja latencia.

### 3.3 Vía inversa con MCP — (a)

Claude Desktop y Claude Code usan servidores MCP locales con la suscripción del usuario. `studio mcp config --client claude-code` ya existe; para Claude Desktop, además de la configuración manual, se puede empaquetar una extensión `.mcpb` (zip con `manifest.json`, se instala desde Settings > Extensions, [soporte](https://support.claude.com/en/articles/12922929-building-desktop-extensions-with-mcpb)). Aquí Claude es el que maneja la app, no al revés.

## 4. Gemini (cuenta Google, AI Pro/Ultra)

### 4.1 Gemini CLI ya no sirve con la suscripción — (c)

«On June 18, 2026, Gemini CLI and Gemini Code Assist IDE extensions will stop serving requests for Google AI Pro and Ultra» y para el uso gratuito de Code Assist individual; sigue solo con API keys de pago y licencias Standard/Enterprise. Lo reemplaza Antigravity CLI ([blog de Google](https://developers.googleblog.com/en/an-important-update-transitioning-gemini-cli-to-antigravity-cli/)).

### 4.2 Antigravity CLI como subproceso — (a)

* **Login**: «Complete the browser-based OAuth flow using your personal Google Account (Free, Pro, or Ultra plan)»; Workspace no incluye planes de Antigravity ([docs](https://antigravity.google/docs/install/)).
* **Headless**: `agy -p` con `--output-format text|json|stream-json`; `json` devuelve `status`, `response` y `usage`. Requiere una sesión interactiva previa; sin credenciales sale con `authentication required` ([headless](https://antigravity.google/docs/cli/headless/)).
* **Cuotas**: gratis, «a weekly rate limit»; AI Pro, «refreshed every five hours until the weekly limit is reached»; Ultra, la más alta. Sin cifras publicadas ([planes](https://antigravity.google/docs/plans/)).
* **Términos** ([sección 6](https://antigravity.google/terms?hl=en)): prohíben usar «credentials (such as OAuth tokens) provided by the Antigravity service» en software de terceros, usar el harness como «raw model proxy for an external agent loop or inference backend» y compartir el plan entre usuarios. Permiten «running the unmodified Antigravity harness through its supported interfaces», con ejemplos explícitos: una UI de terceros vía ACP, «calling it as a tool or subagent from another harness» y «using the Antigravity CLI in headless mode». La sanción es suspender Antigravity, no la cuenta de Google.
* **Matiz**: «raw model proxy … inference backend» es justo lo que sería usarlo como motor del asistente para cada sugerencia. Llamarlo como subagente para una tarea completa encaja mejor en la excepción que mandarle prompts sueltos en bucle.

### 4.3 API de Gemini gratis (AI Studio) — (a), sin suscripción

No es la suscripción, pero no cuesta: una API key gratuita con límites por proyecto ([límites](https://aistudio.google.com/docs/rate-limits)). Contra: en el free tier el contenido se usa para mejorar los productos y pueden leerlo revisores humanos ([términos](https://aistudio.google.com/docs/terms), vigentes desde el 2026-03-23), y en la EEA, Suiza y Reino Unido solo se permiten servicios de pago si se ofrece a usuarios.

## 5. Pruebas de concepto

Las cinco vías se probaron con la cuota real y la tarea `subtitles_correct`: [02-pruebas-de-concepto.md](02-pruebas-de-concepto.md) (40 escenarios, código en [`poc/`](poc/)).

## 6. Recomendación

1. **ChatGPT con Sign in with ChatGPT (2.1)** es la primera candidata: oficial, pensada para apps open source locales, sin binarios externos y con OAuth propio de la app. Antes de una spec: escribir a OpenAI por el formulario para confirmar que una app gratuita y pública no necesita aprobación, y probar el flujo con una cuenta Plus en una prueba de concepto (`tmp/`).
2. **Claude y Gemini por su CLI oficial (3.2 y 4.2)** como proveedores opcionales «usa tu CLI instalado»: detectar el binario, pedirle al usuario que inicie sesión ahí y lanzar `claude -p` o `agy -p` por tarea. Más simple de construir, pero depende de políticas que cambiaron dos veces en 2026; se documenta como bajo responsabilidad del usuario.
3. **El asistente local (llama.cpp) sigue siendo el predeterminado**: no depende de nadie y no gasta cuota.
4. **MCP (`studio mcp`) ya cubre la vía inversa** con los tres; sumar una extensión `.mcpb` para Claude Desktop es lo único barato que falta.

Fuera de alcance de esta investigación: precios de las API por token (descartadas por el usuario) y los planes de empresa (Team, Enterprise, Workspace).

## Fuentes

* OpenAI: [siwc](https://developers.openai.com/siwc), [token-sharing-open-source](https://developers.openai.com/siwc/token-sharing-open-source), [preview-limitations](https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations), [request-client-id](https://developers.openai.com/siwc/request-client-id), [ayuda Sign in with ChatGPT](https://help.openai.com/en/articles/20001410-sign-in-with-chatgpt), [app-server](https://learn.chatgpt.com/docs/app-server), [auth de Codex](https://learn.chatgpt.com/docs/auth), [límites ChatGPT y Codex](https://help.openai.com/en/articles/20001625-understand-chatgpt-and-codex-usage-limits), [MCP en ChatGPT](https://help.openai.com/en/articles/12584461-developer-mode-and-mcp-connectors).
* Anthropic: [legal and compliance](https://code.claude.com/docs/en/legal-and-compliance), [authentication](https://code.claude.com/docs/en/authentication), [extensiones .mcpb](https://support.claude.com/en/articles/12922929-building-desktop-extensions-with-mcpb); [Zed, 2026-05-14 y 2026-06-16](https://zed.dev/blog/anthropic-subscription-changes); [The Register, 2026-02-20](https://assets.theregister.com/2026/02/20/anthropic_clarifies_ban_third_party_claude_access/).
* Google: [blog, 2026-05-19](https://developers.googleblog.com/en/an-important-update-transitioning-gemini-cli-to-antigravity-cli/), [términos de Antigravity](https://antigravity.google/terms?hl=en), [instalación](https://antigravity.google/docs/install/), [headless](https://antigravity.google/docs/cli/headless/), [planes](https://antigravity.google/docs/plans/), [límites de AI Studio](https://aistudio.google.com/docs/rate-limits), [términos de AI Studio](https://aistudio.google.com/docs/terms).
