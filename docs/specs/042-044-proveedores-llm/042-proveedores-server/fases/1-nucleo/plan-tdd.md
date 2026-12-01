# Spec 042, fase 1: núcleo

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `042-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-042/` o `tmp/spec-042/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: el reintento común sobre cualquier transporte y el runner aislado de los CLIs. **AC**: AC-1, AC-2. **Depende de**: nada.

## Ciclos TDD

#### Ciclo C1: `client.ask` sobre un transporte [AC-1]

- **RED**: `server/tests/unit/src/content_studio/llm/test_client.py`
  - `test_ac1_ask_retries_once_with_the_error`: un `send` falso devuelve `{"cues": []}` sin un id pedido y después la respuesta buena; WHEN `ask(send, messages, rule, check)` THEN el segundo pedido trae el mensaje «The answer is invalid: …» y devuelve la buena.
  - `test_ac1_ask_gives_invalid_output_after_two`: dos respuestas malas → `LlmError('llm_invalid_output')` con `problems`.
  - `test_ac1_ask_passes_model`: el `model` llega al transporte.
  - Los tests de `chat` de hoy siguen sin cambios (mismo cuerpo HTTP).
  - Falla porque `ask` no existe.
- **GREEN**: `server/src/content_studio/llm/client.py`: `ask` con el bucle de `chat`; `chat` arma su `send` y delega. Verify: `uv run pytest server/tests/unit/src/content_studio/llm/test_client.py -q`.
- **REFACTOR**: `_errors` sigue siendo la única validación.

#### Ciclo C2: runner de CLIs [AC-2]

- **RED**: `server/tests/unit/src/content_studio/llm/providers/test_cli.py` con un ejecutable falso (`server/tests/unit/src/content_studio/llm/providers/fake_cli.py`, lanzado con `sys.executable`) que escribe en un JSON lo que recibió (argv, stdin, cwd y entorno).
  - `test_ac2_prompt_goes_by_stdin`: el texto con `& | %PATH%` llega entero por stdin y no está en argv.
  - `test_ac2_runs_in_an_empty_temp_dir`: el cwd no es el del proceso y está vacío al empezar.
  - `test_ac2_env_without_claude_code`: con `CLAUDECODE` y `CLAUDE_CODE_ENTRYPOINT` en el entorno del test, el hijo no los ve; `PATH` sí.
  - `test_ac2_timeout_and_missing`: un falso que duerme más que el timeout → `llm_timeout`; una ruta inexistente → `llm_provider_missing`.
- **GREEN**: `server/src/content_studio/llm/providers/cli.py` (`run`, `clean_env`, `which`) y `providers/__init__.py`. Verify: `uv run pytest server/tests/unit/src/content_studio/llm/providers/test_cli.py -q`.
- **REFACTOR**: ninguno.

## Matriz e2e

No aplica.
