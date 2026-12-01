# Spec 042: contexto y decisión

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `042-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-042/` o `tmp/spec-042/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Precondición

No aplica: es la primera spec del lote. Antes del primer commit se comprueba que las PoC están en `dev`:

```bash
git cat-file -e origin/dev:docs/research/suscripciones-ia/02-pruebas-de-concepto.md || echo FALLA
```

## 2. Contexto

El asistente (spec 021) corre siempre con un modelo local en `llama-server`: el worker lo arranca con el turno de la GPU y cada tarea llama a `client.chat(url, messages, rule)`. El usuario tiene suscripciones de Claude, ChatGPT y Google, y no quiere la API por token. La investigación ([`docs/research/suscripciones-ia/`](../../../research/suscripciones-ia/README.md)) y sus 40 pruebas de concepto mostraron que los CLIs oficiales, con el login que hace el propio usuario, resuelven las tareas reales en 3–18 s.

### Términos

| Término | Significado | En el código |
| :--- | :--- | :--- |
| Proveedor | Quién responde una tarea: el modelo local o un CLI con la suscripción | `llm/providers/`, `PROVIDERS` |
| Transporte | La función que manda los mensajes y devuelve el texto de la respuesta | `send(messages, rule, model)` |
| Grupo de tareas | `script` (revisar guion), `music` (describir), `subtitles` (traducir, corregir, palabras clave), `publish` | `GROUPS` |
| Esquema estricto | La forma que exige OpenAI: objetos cerrados y todas las propiedades en `required` | `schema.strict` |

### Hallazgos de la exploración

- **Las tareas ya están desacopladas del transporte.** Cada `tasks/<tarea>.run(params, ask)` recibe `ask(messages, rule, check)`; `task_main.main` arma `ask` con `functools.partial(client.chat, url, …)` (`llm/task_main.py`).
- **El reintento vive en `client.chat`.** Valida con `schema.validate` y `check`, y reintenta una vez con el error (`llm/client.py`, `chat`, `ATTEMPTS = 2`).
- **El recurso es fijo por servicio.** `services/llm_task.py` tiene `RESOURCE = 'gpu'` y `queue.enqueue` usa `service.RESOURCE` (`jobs/queue.py`).
- **El worker prepara todo trabajo con `LlmWarm.prepare`**, que arranca `llama-server` para cualquier `llm.*` (`jobs/llm_warm.py`).
- **Claude aislado es 25× más barato en cuota.** `claude -p` sin aislar: 42 675 tokens de entrada y 11 s; con `--tools "" --strict-mcp-config --setting-sources "" --no-session-persistence --disable-slash-commands --system-prompt`: 1 724 y 3,5 s (medido el 2026-12-01, PoC `claude.print_json_*`).
- **`--bare` no lee OAuth** (PoC `claude.bare_skips_oauth`). `claude auth status` da JSON con `loggedIn` y `subscriptionType` en 0,2 s.
- **Codex exige el schema estricto** y su `.cmd` de npm pasa por cmd.exe; el `codex.exe` nativo está bajo `node_modules/@openai/codex` (PoC `codex.output_schema_task`, `native_exe_found`). Sin sesión reintenta 20 s: hay que mirar `codex login status` antes.
- **Antigravity toma como prompt el argumento siguiente a `-p`** y argv tiene tope de 32 767 caracteres; por stdin va `{"event": "user", "message": {...}}` con `--input-format stream-json` (PoC `agy.stream_json_stdin`, `argv_too_long`).
- **Las cinco vías corrigieron los 3 términos del glosario** en la tarea `subtitles_correct` real; la diferencia es la latencia: Claude 3–5 s, Codex 8 s, Antigravity 12–18 s.

## 3. Solución

- Un paquete `llm/providers/` con un transporte por proveedor y un registro con su estado (instalado, sesión, plan y modelos).
- `client.ask(send, messages, rule, check)` con el reintento común; `client.chat` queda como el transporte de `local`.
- El proveedor y el modelo se resuelven al encolar, por grupo de tareas, y quedan en `params.json`; los de suscripción van a la cola de CPU.
- `studio llm` suma `--provider` y `studio llm providers`.

Cada decisión pasó la escalera de plan-format.md §0:

- **D-1: transporte común** — las tareas ya reciben `ask`; basta con separar el envío del reintento. Se descarta que cada proveedor reintente: duplicaría la validación en cuatro lugares.
- **D-2: Factory Method** — hay cuatro productos (y la 044 suma uno), así que la regla lo admite. Se descarta un `if` por proveedor en `task_main`: crecería con cada uno.
- **D-3: CLIs oficiales sin modificar** — es la única vía con la suscripción que los términos de Anthropic y Google admiten (investigación §3.2 y §4.2). Se descarta leer los tokens de `~/.claude` o `~/.codex`: prohibido y frágil.
- **D-4: aislamiento** — sin él, cada pedido carga hooks, MCP y plugins del usuario y gasta 25× más cuota. Se descarta `--bare` porque no lee OAuth.
- **D-5: `codex exec` por pedido** — mismo tiempo que `app-server` (8,1 frente a 7,9 s) sin un proceso vivo que vigilar. Se descarta `app-server` para inferir; sí se usa una vez para `model/list`, cacheado.
- **D-6: `schema.strict`** — una función pura derivada del rule; se descarta reescribir los schemas de las tareas: la validación propia necesita `minLength`, `maximum` y compañía.
- **D-7: recurso por proveedor** — un pedido a la nube no usa la GPU y no debe apagar `llama-server` ni esperar el candado. Se descarta un recurso nuevo (`net`): la cola de CPU ya corre en paralelo a la de GPU.
- **D-8: proveedor por grupo** — lo pidió el usuario; cuatro grupos en vez de seis tareas porque las tres de subtítulos comparten pantalla. Se descarta un solo proveedor global.
- **D-9: códigos de error propios** — el usuario tiene que saber si falta el CLI, si no inició sesión o si se le acabó la cuota; `process_failed` no lo dice.
- **D-10: `personal_use_only`** — un campo del registro, sin lógica: la UI decide cómo mostrarlo.

## 4. Fuera de alcance

- La UI (Ajustes por tarea, tarjetas de proveedor, botones de IA): spec [043](../043-proveedores-ui/README.md).
- Sign in with ChatGPT: spec [044](../044-sign-in-chatgpt/README.md).
- Mostrar la cuota restante (`rate_limit_event` de Claude, `account/rateLimits/read` de Codex): ficha `docs/process/02-next/03-llm-cuota-visible.md` en esta spec.
- Iniciar sesión en los CLIs desde la app o instalarlos: el usuario lo hace en su terminal.
- `llm-eval` con proveedores de suscripción.
- Gemini CLI: ya no atiende cuentas de consumidor (investigación §4.1).

## 5. Criterios de aceptación

- **AC-1**: WHEN `client.ask` recibe un transporte cuya primera respuesta no valida el `rule` THEN reintenta una vez con el error en un mensaje de usuario y devuelve la segunda respuesta válida; si tampoco valida, `LlmError('llm_invalid_output')`. Con `local`, el pedido a `llama-server` es idéntico al de hoy.
- **AC-2**: WHEN el runner lanza un CLI THEN lo hace con el prompt por stdin, en una carpeta temporal vacía, sin `CLAUDECODE` ni `CLAUDE_CODE_*` en el entorno, con `CREATE_NO_WINDOW` y un timeout; un timeout da `llm_timeout` y un ejecutable ausente, `llm_provider_missing`.
- **AC-3**: WHEN `claude` responde THEN el comando lleva las banderas de aislamiento, `--system-prompt` con los mensajes `system` y `--json-schema`; se usa `structured_output`; «Not logged in» da `llm_not_logged_in` y un límite de uso, `llm_quota_exceeded`.
- **AC-4**: WHEN `codex` responde THEN se lanza el `codex.exe` nativo si existe, antes se consulta `codex login status` (sin sesión: `llm_not_logged_in` sin lanzar `exec`), `--output-schema` recibe `schema.strict(rule)` y se usa el último `agent_message`. `schema.strict` cierra todo objeto, pone todas las propiedades en `required` y quita las palabras que OpenAI no admite.
- **AC-5**: WHEN `agy` responde THEN el pedido va por stdin como `stream-json`, nunca por argv; el texto sale de `result.response` con `status: SUCCESS`, y un `status` distinto da `llm_provider_failed` con su `error`.
- **AC-6**: WHEN se pide el estado de los proveedores THEN cada uno dice `installed`, `logged_in` (`true`, `false` o `null` si el CLI no lo informa), `plan`, `models` y `personal_use_only`, sin el correo ni ningún token; un CLI ausente da `installed: false`; el resultado se cachea 60 s.
- **AC-7**: Given una tarea con proveedor de suscripción When se encola Then su recurso es `cpu`, el worker no arranca `llama-server` ni toma el candado; con `local` sigue en `gpu` como hoy.
- **AC-8**: WHEN se encola una tarea sin `provider` THEN se usa `llm.provider.<grupo>` (o `local` si falta o no es válido) y `llm.model.<proveedor>`; un `provider` explícito en los params gana; los dos quedan en `params.json`.
- **AC-9**: WHEN se corre `studio llm script-review --provider claude --text …` THEN el trabajo usa Claude; `studio llm providers` imprime el estado en JSON y sale con 0; un `--provider` desconocido sale con 2 (argparse).
- **AC-10**: WHEN se corren las seis tareas con `claude`, `codex` y `agy` en este equipo THEN todas terminan en `done` con un `result.json` válido (verificación final).

## 6. Debe sonar / no debe sonar

No aplica: no toca la salida de audio.
