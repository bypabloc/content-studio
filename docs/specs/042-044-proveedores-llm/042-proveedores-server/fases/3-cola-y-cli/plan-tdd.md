# Spec 042, fase 3: cola y CLI

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `042-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-042/` o `tmp/spec-042/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: cada tarea se encola con su proveedor, en el recurso que corresponde, y `studio llm` lo elige. **AC**: AC-7, AC-8, AC-9. **Depende de**: fase 2.

## Ciclos TDD

#### Ciclo C7: selección por tarea, recurso y `task_main` [AC-7, AC-8]

- **RED**:
  - `server/tests/unit/src/content_studio/services/test_llm_task.py::test_ac8_provider_from_group_setting`: con `llm.provider.subtitles = claude` y `llm.model.claude = haiku`, `prepare` de `subtitles_correct` deja `provider: claude` y `model: haiku`; sin ajuste, `local`; con un valor inválido, `local`.
  - `test_ac8_explicit_provider_wins` y `test_ac8_unknown_provider_rejected` (`invalid_llm_provider`).
  - `test_ac7_resource_by_provider`: `enqueue` deja `gpu` con `local` y `cpu` con `claude`.
  - `test_ac7_command_by_provider`: `build_command` pasa `--provider claude --model haiku` sin `--url`; con `local`, `--url` y `--model` como hoy.
  - `server/tests/unit/src/content_studio/jobs/test_llm_warm.py::test_ac7_cloud_task_does_not_start_server`: `prepare` de un `llm.*` con `provider: claude` no llama a `ensure_running`.
  - `server/tests/unit/src/content_studio/llm/test_task_main.py::test_ac7_runs_with_provider`: con un proveedor falso registrado en el test, `main(['script_review', out, '--provider', 'fake'])` deja `result.json`; los errores nuevos salen con 34–37.
- **GREEN**: `services/llm_task.py`, `jobs/queue.py`, `jobs/llm_warm.py`, `llm/task_main.py` y los textos de `error.*` en `messages/{es,en,pt}.json`. Verify: `uv run pytest server/tests/unit/src/content_studio/services server/tests/unit/src/content_studio/jobs server/tests/unit/src/content_studio/llm -q`.
- **REFACTOR**: ninguno.

#### Ciclo C8: `studio llm` [AC-9]

- **RED**: `server/tests/unit/src/content_studio/cli/test_llm.py`
  - `test_ac9_provider_flag`: `--provider claude` llega a los params; `--provider nope` sale con 2.
  - `test_ac9_providers_subcommand`: `studio llm providers` imprime JSON en una línea con los cuatro ids y sale con 0 (estado simulado).
- **GREEN**: `cli/llm.py`. Verify: `uv run pytest server/tests/unit/src/content_studio/cli/test_llm.py -q` y `uv run studio llm --help`.
- **REFACTOR**: ninguno.

## Matriz e2e

No aplica (la UI es de la 043).
