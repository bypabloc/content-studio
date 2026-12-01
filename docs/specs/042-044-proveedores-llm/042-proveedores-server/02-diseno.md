# Spec 042: diseño

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `042-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-042/` o `tmp/spec-042/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Flujo antes y después

```mermaid
flowchart TD
    A["POST /jobs llm.&lt;tarea&gt; o studio llm"] --> B["llm_task.prepare: provider y model por grupo [AC-8]"]
    B --> C{"provider"}
    C -->|"local [AC-7]"| D["cola gpu, LlmWarm.ensure_running"]
    C -->|"claude, codex, agy [AC-7]"| E["cola cpu, sin candado"]
    D --> F["task_main --provider local --url"]
    E --> G["task_main --provider X --model M"]
    F --> H["client.ask(send=local.send) [AC-1]"]
    G --> I["client.ask(send=PROVIDERS[X].send) [AC-1]"]
    I --> J["cli.run: stdin, cwd vacío, entorno limpio [AC-2]"]
    J --> K["claude -p [AC-3] · codex exec [AC-4] · agy -p [AC-5]"]
```

## 2. CLI y API

| Superficie | Entrada | Salida | Errores |
| :--- | :--- | :--- | :--- |
| `uv run studio llm script-review --provider claude --text "…"` | `--provider {local,claude,codex,agy}` y `--model` (libre si el proveedor no es local) | El `result.json` por stdout, como hoy | exit 1 con `error.<código>` en stderr; exit 2 con un proveedor desconocido |
| `uv run studio llm music-caption --provider agy "…"` | igual | igual | igual |
| `uv run studio llm providers [--refresh]` | — | JSON en una línea: `[{id, installed, logged_in, plan, models, personal_use_only, experimental}]` | exit 0 siempre |
| `POST /jobs` `llm.<tarea>` | `params.provider` y `params.model` opcionales | El trabajo, con `resource` `gpu` o `cpu` | `422` si `provider` no está en `PROVIDERS` |

La API de proveedores (`GET /llm/providers`) es de la 043.

## 3. Datos y migración

Sin migración: todo va en `settings` y en `params.json`.

| Clave o campo | Valor | Por defecto |
| :--- | :--- | :--- |
| `llm.provider.script`, `.music`, `.subtitles`, `.publish` | id de `PROVIDERS` | `local` |
| `llm.model.claude`, `.codex`, `.agy` | id de modelo del CLI, o ausente para el predeterminado del CLI | ausente |
| `params.provider`, `params.model` | lo resuelto al encolar | — |

`select.llm.model` sigue siendo el modelo de `local`.

## 4. Diseño por módulo

### 4.1 `server/src/content_studio/llm/client.py`

- `ask(send, messages, rule, check=None, model=None) -> dict`: el bucle de hoy de `chat` (dos intentos, mensaje de corrección en inglés) sobre un `send(messages, rule, model) -> str`.
- `chat(url, messages, rule, …)` queda con la misma firma y el mismo cuerpo HTTP: arma su `send` (con `stats`) y delega en `ask`. Los tests actuales de `test_client.py` no cambian.

### 4.2 `server/src/content_studio/llm/providers/` (nuevo)

| Archivo | Contenido |
| :--- | :--- |
| `__init__.py` | vacío |
| `base.py` | `Provider` (clase base): `id`, `label`, `personal_use_only`, `experimental`, `send(messages, rule, model)`, `status() -> dict`; `split(messages) -> (system, conversation)` que junta los `system` y serializa el resto como `Usuario:`/`Asistente:` para los CLIs de un solo turno |
| `cli.py` | `run(cmd, stdin, timeout) -> Completed`: carpeta temporal vacía como cwd, `clean_env()`, `CREATE_NO_WINDOW`, `encoding='utf-8'`; `which(name)`; `FileNotFoundError` → `LlmError('llm_provider_missing')`, `TimeoutExpired` → `llm_timeout` |
| `local.py` | `LocalProvider`: `send` llama a `llama-server` (la URL llega en el constructor); `status` dice si el runtime y el modelo elegido están en disco |
| `claude.py` | `ClaudeProvider`: `ISOLATED` (de la PoC), `--output-format json`, `--system-prompt`, `--json-schema`, `--model` si hay; lee `structured_output` o `result`; `status` con `claude auth status` (`loggedIn`, `subscriptionType`, nunca `email`); modelos fijos `haiku`, `sonnet`, `opus` (alias estables del CLI) |
| `codex.py` | `CodexProvider`: `exe()` busca `codex.exe` bajo `%APPDATA%/npm/node_modules/@openai/codex` y si no `which('codex')`; `login status` antes de `exec`; `exec --json --ephemeral --skip-git-repo-check --sandbox read-only --ignore-user-config --output-schema <tmp> [-m M] -`; el último `agent_message`; el `system` va al inicio del prompt; `status` con `login status` y `app-server` `model/list` (un proceso efímero, 15 s de tope) |
| `agy.py` | `AgyProvider`: `-p= --input-format stream-json --output-format stream-json [--model M] [--json-schema S]`; stdin `{"event": "user", "message": {"role": "user", "content": …}}`; lee el evento `result`; `status` con `agy models` (`logged_in: null`: agy no tiene comando de estado) |
| `registry.py` | `PROVIDERS: dict[str, type[Provider]]`, `GROUPS = {'script_review': 'script', 'music_caption': 'music', 'subtitles_translate': 'subtitles', 'subtitles_correct': 'subtitles', 'subtitles_keywords': 'subtitles', 'publish': 'publish'}`, `resolve(conn, task, params) -> (provider, model)` y `status_all(refresh=False)` con caché de 60 s en memoria |

Errores al leer la salida de un CLI:

| Señal | Código |
| :--- | :--- |
| Ejecutable ausente | `llm_provider_missing` |
| Claude: «Not logged in» · Codex: `login status` sin «Logged in» · agy: `authentication required` | `llm_not_logged_in` |
| Claude: `is_error` con `rate_limit` o «usage limit» · Codex: `usage_limit` o 429 · agy: `RESOURCE_EXHAUSTED` o «quota» | `llm_quota_exceeded` |
| Timeout (300 s) | `llm_timeout` |
| Exit distinto de 0 u otra salida sin JSON | `llm_provider_failed` (las últimas líneas al log del trabajo) |

### 4.3 `server/src/content_studio/llm/schema.py`

`strict(rule) -> dict`: copia profunda donde cada `object` lleva `additionalProperties: false` y todas sus `properties` en `required`; quita `minLength`, `maxLength`, `pattern`, `minimum`, `maximum`, `minItems` y `maxItems`. Doctest con el `cues.SCHEMA`.

### 4.4 Cola: `services/llm_task.py`, `jobs/queue.py`, `jobs/llm_warm.py`, `llm/task_main.py`

- `llm_task.service(task)`: `prepare` resuelve `provider` y `model` (`registry.resolve`) antes del `prepare` propio de la tarea; `validate` rechaza un `provider` fuera de `PROVIDERS` (`invalid_llm_provider`); nuevo `resource(params)`: `gpu` si `provider == 'local'`, si no `cpu`. `build_command` pasa `--provider` y, para `local`, `--url` y `--model` como hoy; para los otros, `--model` solo si hay.
- `queue.enqueue`: `getattr(service, 'resource', None)` y si no `service.RESOURCE`. `retry` ya copia el recurso del trabajo.
- `LlmWarm.prepare`: un `llm.*` con `provider` distinto de `local` devuelve sus params sin arrancar `llama-server`.
- `task_main`: `--provider` (por defecto `local`), `--url` obligatorio solo con `local`, `--model` libre con los demás; arma `send` del proveedor y llama a `client.ask`. `EXIT_CODES` suma `llm_provider_missing: 34`, `llm_not_logged_in: 35`, `llm_quota_exceeded: 36`, `llm_provider_failed: 37`.

### 4.5 `cli/llm.py`

`--provider` con `choices=sorted(PROVIDERS)` en `script-review` y `music-caption`; `--model` deja de tener `choices` fijos (se valida en el servicio para `local`); subcomando `providers [--refresh]`. Está en 65 líneas: cabe.

## 5. Textos

| Clave en `messages/{es,en,pt}.json` | Texto en es |
| :--- | :--- |
| `error.llm_provider_missing` | No encontramos el programa de este proveedor. Instala el programa y vuelve a intentarlo. |
| `error.llm_not_logged_in` | Inicia sesión en el programa del proveedor (por ejemplo, `claude` y luego `/login`) y vuelve a intentarlo. |
| `error.llm_quota_exceeded` | Se acabó el uso incluido en tu suscripción por ahora. Espera a que se renueve o elige otro proveedor. |
| `error.llm_provider_failed` | El proveedor no respondió bien. Revisa el log del trabajo. |
| `error.invalid_llm_provider` | Ese proveedor del asistente no existe. |
