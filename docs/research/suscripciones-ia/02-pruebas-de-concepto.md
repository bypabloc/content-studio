# Pruebas de concepto: la suscripción desde la app

> Parte de [Suscripciones de IA](README.md). Medidas el 2026-12-01 en Windows 11 con Python 3.15.2, con la cuota real de las cuentas de este equipo: Claude Max 5x, ChatGPT Plus (Codex) y Google (Antigravity). Pedidos chicos: una corrida completa gasta unos pocos por ciento de cada ventana.

## Cómo correrlas

```bash
uv run python docs/research/suscripciones-ia/poc/run_all.py                    # todo; o: claude codex app_server agy siwc
uv run python docs/research/suscripciones-ia/poc/siwc_login.py                 # una vez, interactivo: abre el navegador
```

El reporte queda en `tmp/suscripciones-poc/report.json` y el proceso sale con 1 si un escenario falla. Solo stdlib. Cada CLI corre en una carpeta temporal vacía (sin `CLAUDE.md`, `AGENTS.md` ni repo) y sin las variables de la sesión de Claude Code que lo lanza.

**La tarea de prueba** es la real de `subtitles_correct` (spec 021): el prompt de `llm/prompts/subtitles_correct.md`, cinco cues mal transcritos («content estudio», «hart mula», «kwen tres tts») y un glosario con `Content Studio`, `HeartMuLa` y `Qwen3-TTS`. Se valida con `llm/schema.validate` y `cues.ids_check`, y se cuentan los términos del glosario corregidos (máximo 3).

| Archivo | Qué prueba |
| :--- | :--- |
| [`poc/common.py`](poc/common.py) | Correr un CLI aislado, medir, extraer el JSON y calificar la respuesta |
| [`poc/claude_cli.py`](poc/claude_cli.py) | `claude -p` (§3.2): aislado o no, `--json-schema`, Haiku, `stream-json`, sin sesión, `--bare`, stdin y paralelo |
| [`poc/codex_cli.py`](poc/codex_cli.py) | `codex exec` (§2.2): `codex.exe` nativo frente al `.cmd` de npm, `--output-schema`, effort y sin sesión |
| [`poc/codex_app_server.py`](poc/codex_app_server.py) | `codex app-server` (JSON-RPC por stdio): cuenta, modelos, límites de uso y turnos con `outputSchema` |
| [`poc/agy_cli.py`](poc/agy_cli.py) | `agy -p` (§4.2): modelos, `--json-schema`, stdin `stream-json`, herramientas expuestas y límite de argv |
| [`poc/siwc.py`](poc/siwc.py) | Sign in with ChatGPT (§2.1): OIDC, URL de autorización, login con PKCE y loopback, Responses API y refresh |
| [`poc/siwc_login.py`](poc/siwc_login.py) | El login interactivo: navegador, callback en loopback y canje con PKCE |
| [`poc/run_all.py`](poc/run_all.py) | Corre los módulos y fusiona el reporte |

## Resultado: la misma tarea con cada vía

| Vía | Segundos | Tokens de entrada | JSON válido | Glosario | Notas |
| :--- | ---: | ---: | :--- | :--- | :--- |
| `claude -p` aislado, Opus, `--json-schema` | 3,5 | 1 724 | Sí | 3/3 | `structured_output` llega ya validado |
| `claude -p` aislado, Haiku | 2,9–5,1 | 1 747 | Sí | 3/3 | Lo más rápido medido |
| `claude -p` sin aislar | 11,1 | 42 675 | Sí | 3/3 | Carga el system prompt de Claude Code, herramientas, hooks y MCP del usuario: **25× más cuota** |
| `codex exec` con `--output-schema` estricto | 8,1 | 24 640 | Sí | 3/3 | El harness de Codex pesa ~24k tokens por pedido (mitad en caché) |
| `codex app-server`, primer turno | 7,9 | — | Sí | 3/3 | El proceso queda abierto |
| `codex app-server`, segundo turno, effort low | 6,7 | — | Sí | 3/3 | |
| `agy -p`, modelo por defecto | 18,0 | 2 068 | Sí | 3/3 | |
| `agy -p`, `gemini-4-neon-low`, effort low | 12,6 | 2 060 | Sí | 3/3 | |
| `agy -p` con `--json-schema` | 14,4 | 13 946 | Sí | 3/3 | El schema suma ~12k tokens de entrada |
| Sign in with ChatGPT, Responses API | — | — | — | — | Probado en la app (2026-12-01, spec 044): login real, seis tareas en 44 s; el ID token no trae el plan |

Las cinco vías corrigieron los tres términos y devolvieron los cinco id. La calidad no las distingue en esta tarea; la latencia y la cuota sí.

## Escenarios (40)

| Escenario | Resultado | Hallazgo para la implementación |
| :--- | :--- | :--- |
| `claude.auth_status` | PASS | `claude auth status` devuelve JSON (`loggedIn`, `authMethod: claude.ai`, `subscriptionType`, `planTier`) en 0,2 s. También trae el correo: la app no lo guarda ni lo muestra |
| `claude.print_json_isolated` | PASS | Las banderas `--tools "" --strict-mcp-config --setting-sources "" --no-session-persistence --disable-slash-commands` y `--system-prompt` propio bajan a ~1,2k tokens y 3,5 s |
| `claude.print_json_default` | PASS | Sin aislar: 42k tokens, 11 s, y corren los hooks y plugins del usuario. **Aislar es obligatorio** |
| `claude.json_schema` | PASS | `--json-schema` acepta el schema de la tarea tal cual (sin modo estricto) |
| `claude.model_haiku` | PASS | `--model haiku` sirve: el JSON reporta `total_cost_usd` como costo equivalente aunque no se cobra |
| `claude.stream_json` | PASS | Con `--verbose` llegan `system`, `assistant`, `rate_limit_event` y `result`. `rate_limit_event` trae `status`, `resetsAt` y `rateLimitType` (`seven_day`, `five_hour`): la app puede mostrar la cuota |
| `claude.not_logged_in` | PASS | Con `CLAUDE_CONFIG_DIR` vacío sale con 1 en 0,9 s: «Not logged in · Please run /login». No se cuelga |
| `claude.bare_skips_oauth` | PASS | `--bare` no lee OAuth: **la app no puede usar `--bare`**; el aislamiento va con las banderas de arriba |
| `claude.stdin_is_literal` | PASS | El prompt por stdin llega literal (`&`, `\|`, `%PATH%`, `$(whoami)`) |
| `claude.parallel_three` | PASS | Tres pedidos a la vez: 4,9, 2,9 y 5,2 s. La suscripción no los serializa |
| `codex.native_exe_found` | PASS | npm instala `codex.CMD`; el `codex.exe` nativo está en `%APPDATA%/npm/node_modules/@openai/codex/**`. La app lanza el `.exe` |
| `codex.cmd_shim_injection` | PASS | Con Python 3.15 y este shim, `x&echo …` no se inyectó; igual el texto del usuario nunca va por argv a un `.cmd` |
| `codex.login_status` | PASS | `codex login status`: «Logged in using ChatGPT», instantáneo |
| `codex.exec_plain` | PASS | `exec --json --ephemeral --skip-git-repo-check --sandbox read-only --ignore-user-config -` con stdin: eventos JSONL; la respuesta es el último `agent_message` |
| `codex.output_schema_task` | PASS (rechazo esperado) | El schema de la tarea falla: «Invalid schema … additionalProperties». **OpenAI exige el schema estricto** (objetos cerrados, todo `required`, sin `minLength`); la validación propia sigue en `llm/schema` |
| `codex.output_schema_strict` | PASS | Con la variante estricta, JSON válido en 8,1 s |
| `codex.low_effort` | PASS | `-c model_reasoning_effort="low"` no acorta esta tarea (8,4 s) |
| `codex.not_logged_in` | PASS | Con `CODEX_HOME` vacío reintenta 5 veces (401) y tarda 20 s; además clona plugins en esa carpeta. **La app consulta `login status` antes de cada pedido** |
| `app_server.initialize_and_account` | PASS | `initialize` + `account/read` en 1,4 s: `type: chatgpt`, `planType: plus` |
| `app_server.models` | PASS | `model/list` da los modelos de la cuenta (`gpt-6.2-sol`, `gpt-6.1-terra`…) para el selector |
| `app_server.rate_limits` | PASS | `account/rateLimits/read`: ventana de 300 min (3 % usado) y de 10 080 min (1 %). La app puede mostrar la cuota |
| `app_server.turn_cold` / `turn_warm_low` | PASS | `thread/start` efímero con `developerInstructions` y `turn/start` con `outputSchema`: 7,9 y 6,7 s |
| `agy.models` | PASS | 20 modelos: Gemini 4 (Neon, Carbon, Hydrogen, por nivel de effort) y **también Claude Opus y Sonnet con la cuota de Google** |
| `agy.print_json_default` / `print_json_fast` | PASS | `-p=<prompt>` pegado: con `-p <prompt>` agy toma la siguiente bandera como prompt y sale con 2 (y tardó 107 s en avisar) |
| `agy.json_schema` | PASS | `--json-schema` acepta el schema tal cual, pero suma ~12k tokens de entrada |
| `agy.stream_json_stdin` | PASS | Por stdin: `{"event": "user", "message": {"role": "user", "content": "…"}}` con `--input-format stream-json --output-format stream-json`. Eventos `init`, `step_update` y `result` |
| `agy.tools_exposed` | PASS | El `init` lista **60 herramientas** (shell, navegador, archivos, `generate_image`), también con `--mode plan`. Un subtítulo con una instrucción maliciosa podría pedirlas: correr en carpeta vacía y en modo sin aprobación (las denegadas se saltan) |
| `agy.argv_too_long` | PASS | 40 000 caracteres por argv: `WinError 206`. Los pedidos largos van por stdin |
| `agy.profile_override_keeps_session` | PASS | Con `USERPROFILE`, `HOME` y `APPDATA` vacíos la sesión sigue: la credencial vive fuera del perfil. «Sin sesión» se detecta por el error del pedido |
| `siwc.discovery` | PASS | OIDC publica authorize, token y revocación, y PKCE solo S256. `chatgpt.tokens.use.direct` no figura en `scopes_supported`, pero el authorize lo acepta |
| `siwc.authorize_reachable` | PASS | Con `client_id=dynamic_agent_client`, `agent_name_hint` y `ext_agent_host_id` (`urn:uuid:…`), 302 a `auth.openai.com/log-in` |
| `siwc.short_state_rejected` | PASS | Un `state` de 5 caracteres da 400 `invalid_authorize_request` sin decir qué falla. Sin `agent_name_hint` o sin `scope`, lo mismo |
| `siwc.api_without_token` | PASS | `api.openai.com/v1/models` sin token: 401 |
| `siwc.models_with_token`, `responses_plain`, `responses_json_schema`, `refresh_rotates` | Pendiente | Saltados en la PoC; cubiertos por la corrida real del proveedor `chatgpt` de la app (spec 044) |

## Qué decide esto para la implementación

1. **Un contrato común**: las tareas del asistente ya reciben `ask(messages, rule, check)` y devuelven un `dict` (`llm/task_main.py`). Cada proveedor implementa ese `ask`; las tareas, los prompts y la validación propia no cambian.
2. **Claude por `claude -p` aislado** es la vía más rápida (3–5 s) y la que menos cuota gasta. Prompt por stdin, `--json-schema` con el schema de la tarea, `auth status` para el estado.
3. **ChatGPT**: con la cuenta personal, `codex exec` o `app-server` (8 s). Sign in with ChatGPT queda como la vía para distribuir cuando se confirme el login. Exige el schema estricto: un conversor `strict(schema)` en un solo lugar.
4. **Gemini por `agy -p`** funciona, pero es la más lenta (12–18 s) y la que más herramientas expone. Para textos largos, stdin `stream-json`.
5. **Estado y cuota visibles**: `claude auth status`, `codex login status` y `agy models` para saber si hay sesión. `rate_limit_event` (Claude) y `account/rateLimits/read` (Codex) para la cuota.
6. **Nunca leer credenciales**: ninguna vía necesita tocar `~/.claude`, `~/.codex` ni `~/.gemini`.
