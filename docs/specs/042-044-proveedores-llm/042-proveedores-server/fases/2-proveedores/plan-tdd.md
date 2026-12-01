# Spec 042, fase 2: proveedores

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `042-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-042/` o `tmp/spec-042/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: Claude, Codex y Antigravity responden una tarea y dicen su estado; el registro los reúne. **AC**: AC-3, AC-4, AC-5, AC-6. **Depende de**: fase 1.

Los tests usan `fake_cli.py` con salidas copiadas de las PoC (`tmp/suscripciones-poc/report.json` y las líneas JSONL reales de cada CLI), nunca los CLIs reales.

## Ciclos TDD

#### Ciclo C3: Claude [AC-3]

- **RED**: `server/tests/unit/src/content_studio/llm/providers/test_claude.py`
  - `test_ac3_isolated_command`: el comando lleva `-p --output-format json --tools "" --strict-mcp-config --setting-sources "" --no-session-persistence --disable-slash-commands`, `--system-prompt` con los mensajes `system`, `--json-schema` con el rule y `--model` solo si hay; nunca `--bare`.
  - `test_ac3_reads_structured_output` y `test_ac3_falls_back_to_result_text`.
  - `test_ac3_not_logged_in` («Not logged in · Please run /login», exit 1) → `llm_not_logged_in`; `test_ac3_quota` (`is_error` con límite de uso) → `llm_quota_exceeded`.
  - `test_ac3_status_hides_email`: `auth status` con `email` → el estado no lo trae; `plan` = `subscriptionType`.
- **GREEN**: `providers/base.py` (`Provider`, `split`) y `providers/claude.py`. Verify: `uv run pytest server/tests/unit/src/content_studio/llm/providers/test_claude.py -q`.
- **REFACTOR**: lo común de leer JSON de un CLI, en `base.py`.

#### Ciclo C4: Codex y `schema.strict` [AC-4]

- **RED**: `server/tests/unit/src/content_studio/llm/test_schema.py::test_ac4_strict_closes_objects` (doctest y test con `cues.SCHEMA`: `additionalProperties: false`, todo `required`, sin `minLength`); `server/tests/unit/src/content_studio/llm/providers/test_codex.py`:
  - `test_ac4_prefers_native_exe`: con un `codex.cmd` y un `codex.exe` en carpetas temporales, elige el `.exe`.
  - `test_ac4_checks_login_first`: `login status` sin «Logged in» → `llm_not_logged_in` y `exec` no se lanza.
  - `test_ac4_exec_command_and_schema`: `exec --json --ephemeral --skip-git-repo-check --sandbox read-only --ignore-user-config --output-schema <archivo> -`; el archivo tiene el schema estricto.
  - `test_ac4_last_agent_message` y `test_ac4_turn_failed` (`turn.failed` → `llm_provider_failed`; `usage_limit` → `llm_quota_exceeded`).
- **GREEN**: `llm/schema.py` (`strict`) y `providers/codex.py`. Verify: `uv run pytest server/tests/unit/src/content_studio/llm/providers/test_codex.py server/tests/unit/src/content_studio/llm/test_schema.py -q`.
- **REFACTOR**: ninguno.

#### Ciclo C5: Antigravity [AC-5]

- **RED**: `server/tests/unit/src/content_studio/llm/providers/test_agy.py`
  - `test_ac5_prompt_by_stdin_stream_json`: argv tiene `-p=` vacío y `--input-format stream-json --output-format stream-json`; stdin es una línea `{"event": "user", "message": {"role": "user", "content": …}}` con el system adelante.
  - `test_ac5_reads_result_event`; `test_ac5_error_status` (`status: ERROR` → `llm_provider_failed`; `authentication required` → `llm_not_logged_in`).
- **GREEN**: `providers/agy.py`. Verify: `uv run pytest server/tests/unit/src/content_studio/llm/providers/test_agy.py -q`.
- **REFACTOR**: ninguno.

#### Ciclo C6: registro y estado [AC-6]

- **RED**: `server/tests/unit/src/content_studio/llm/providers/test_registry.py`
  - `test_ac6_every_provider_reports_status`: con los CLIs falsos, cada entrada trae `id`, `installed`, `logged_in`, `plan`, `models`, `personal_use_only` y `experimental`; `codex` con `personal_use_only: true`.
  - `test_ac6_missing_cli`: sin el ejecutable, `installed: false` y `models: []`, sin excepción.
  - `test_ac6_status_cached`: dos llamadas seguidas lanzan los CLIs una vez; `refresh=True` los relanza.
  - `test_ac6_local_status`: `local` dice si están el runtime y el modelo elegido.
- **GREEN**: `providers/local.py` y `providers/registry.py`. Verify: `uv run pytest server/tests/unit/src/content_studio/llm/providers -q`.
- **REFACTOR**: ninguno.

## Matriz e2e

No aplica.
