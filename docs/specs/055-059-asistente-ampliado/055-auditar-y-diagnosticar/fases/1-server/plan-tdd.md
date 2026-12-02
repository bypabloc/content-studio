# Spec 055, fase 1: server

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `NN-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-NN/` o `tmp/spec-NN/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: las dos tareas, el grupo y el CLI. **AC**: AC-1, AC-2, AC-3, AC-6. **Depende de**: nada.

## Ciclos TDD

#### Ciclo C1: `script_audit` [AC-1]

- **RED**: `server/tests/unit/src/content_studio/llm/tasks/test_script_audit.py::test_ac1_audita_con_duracion_del_codigo` y `test_ac1_indice_fuera_de_rango_reintenta` con un `ask` falso.
- **GREEN**: `llm/tasks/script_audit.py` (`SCHEMA`, `validate`, `check`, `run`) y `llm/prompts/script_audit.md`. Verify: `uv run pytest server/tests/unit/src/content_studio/llm/tasks/test_script_audit.py -q`.
- **REFACTOR**: `PARAGRAPH` se importa de `script_review`.

#### Ciclo C2: `job_diagnose` [AC-2]

- **RED**: `test_job_diagnose.py::test_ac2_prepare_agrega_error_y_cola_del_log`, `test_ac2_valida_solo_trabajos_con_error` y `test_ac2_run_devuelve_causa_y_pasos` (base temporal y log en `tmp_path`).
- **GREEN**: `llm/tasks/job_diagnose.py` (`prepare`, `validate`, `run`, `context(conn, job_id, logs)` reutilizable por el chat) y `llm/prompts/job_diagnose.md`. Verify: el test.

#### Ciclo C3: grupo `general` [AC-3]

- **RED**: `test_registry.py::test_ac3_general_usa_su_proveedor`.
- **GREEN**: `GROUPS` suma `script_audit: script` y `job_diagnose: general`; `TASKS` las dos.

#### Ciclo C4: CLI [AC-6]

- **RED**: `server/tests/unit/src/content_studio/cli/test_llm.py::test_ac6_script_audit_y_diagnose` (los parsers y los params encolados).
- **GREEN**: subcomandos en `cli/llm.py` (o el módulo que hoy arma `script-review`).

## Matriz e2e

No aplica (fase 2).
