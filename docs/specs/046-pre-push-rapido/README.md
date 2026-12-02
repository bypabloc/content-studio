# Spec 046: pre-push más rápido (cobertura del changeset, pytest en paralelo y motores aislados en los tests)

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../process/WARNING/README.md) (ficha `046-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`tmp/spec-046/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

| Campo | Valor |
| :--- | :--- |
| Tipo | chore |
| Escala | Micro (2 archivos de código: `devtools/test_runner/unit.py` y el `conftest.py` de la API) |
| Rama | `chore/046-pre-push-rapido` desde `origin/dev`, en `../content-studio-worktrees/046-pre-push-rapido/` |
| Depende de | ninguna |
| Origen | [`docs/research/proceso-desarrollo/`](../../research/proceso-desarrollo/README.md) §3 |

## Objetivo

Que la etapa `unit` del pre-push baje de unos 7 minutos a unos 2. Para eso: medir la cobertura solo de los archivos del changeset, correr pytest con los workers de `CS_TEST_WORKERS`, y que los tests de la API no recorran los venvs reales del checkout.

## Contexto y hallazgos (medidos el 2026-12-01)

* `pytest` con `--cov` de todo `server/src` y `devtools`, en serie: **7 min 09 s**. Con `-n 6 --dist worksteal`: 4 min 49 s. Sin cobertura y con `-n 6`: **1 min 37 s**.
* `unit.coverage_report` mide todo, pero `check_coverage` solo exige el 80 % a los archivos del changeset. Con `sys.monitoring` (el default de coverage en 3.14 o más), lo que queda fuera de `include` no se instrumenta.
* Los tres tests más lentos (25, 22 y 9 s) llaman a `GET /engines`. `installer.list_engines` mide con `_external_size` los venvs de `paths.NARRATION` y `paths.MUSIC`, que en los tests son los del checkout (en un worktree, enlaces a los del principal, de varios GB).
* En paralelo hubo fallos intermitentes en `mix/test_render.py::test_sidechain_mode_renders_the_mix_length_at_the_target_loudness` y `test_hooks.py::test_prepare_commit_msg_removes_attribution_and_pre_push_protects_main`. Con 12 repeticiones y `-n 6`, solos, pasan siempre: dependen de la carga del equipo.

## Decisiones cerradas

1. **D-1**: la cobertura se limita con un `coveragerc` temporal (`[run] include` con los archivos del alcance) y `--cov` sin fuente. Se descarta `--cov=<archivo>`, porque `source` de coverage solo acepta paquetes o carpetas.
2. **D-2**: sin archivos del alcance (un changeset de docs), pytest corre sin `--cov`. `--write-baseline` sigue midiendo todo.
3. **D-3**: los workers salen de `CS_TEST_WORKERS` (lo exporta `mem_cap`), con `--dist worksteal`. Sin la variable o con 1, en serie. `pytest-xdist` entra como dependencia de desarrollo.
4. **D-4**: el fixture `api` apunta `paths.NARRATION` y `paths.MUSIC` a carpetas vacías de `tmp_path`. Los tests que necesitan un venv externo ya los reemplazan.
5. **D-5**: un test intermitente que vuelva a fallar en la verificación final se corrige en esta spec. Si no se reproduce, queda en `PENDING/` con el comando que lo estresa.

## Fuera de alcance

Selección de tests por impacto (`testmon`), el sello por árbol para no repetir el pre-push, y cambiar las etapas `e2e`, `budget` o `tauri-check`.

## AC

* **AC-1**: WHEN la etapa `unit` corre con archivos del alcance THEN el comando de pytest lleva `--cov` con un `coveragerc` cuyo `include` son solo esos archivos.
* **AC-2**: WHEN el changeset no tiene archivos del alcance THEN pytest corre sin `--cov`, y `write_coverage_baseline` sigue midiendo `server/src/content_studio` y `devtools`.
* **AC-3**: WHEN `CS_TEST_WORKERS` vale N > 1 THEN el comando lleva `-n N --dist worksteal`; sin la variable, no lleva `-n`.
* **AC-4**: GIVEN el fixture `api` WHEN un test lista los motores THEN `paths.NARRATION` y `paths.MUSIC` están dentro de `tmp_path`.
* **AC-5** (medición): la etapa `unit` sobre un changeset de un archivo tarda menos de 3 minutos en este equipo, sin fallos en tres corridas.

## Ciclos TDD

| Ciclo | RED | GREEN |
| :--- | :--- | :--- |
| C1 | `devtools/tests/unit/test_runner/test_unit.py::test_ac1_coverage_only_of_the_scope` y `test_ac2_without_scope_no_coverage` | `unit.pytest_command(scope, workers, rc)` y `coverage_report(root, scope)` |
| C2 | `test_ac3_workers_from_the_environment` | `unit.workers()` lee `CS_TEST_WORKERS` |
| C3 | `server/tests/unit/src/content_studio/api/routes/test_engines.py::test_ac4_the_api_fixture_isolates_the_engine_folders` | `api` del `conftest.py` con `monkeypatch` |

## Archivos

| Acción | Archivo | Verify |
| :--- | :--- | :--- |
| Modificar | `devtools/test_runner/unit.py` | `uv run pytest devtools/tests/unit/test_runner/test_unit.py` |
| Modificar | `devtools/tests/unit/test_runner/test_unit.py` | ídem |
| Modificar | `server/tests/unit/src/content_studio/api/conftest.py` y `api/routes/test_engines.py` | `uv run pytest server/tests/unit/src/content_studio/api/routes/test_engines.py` |
| Modificar | `pyproject.toml` y `uv.lock` (`pytest-xdist`) | `uv sync` |

## Commit

`chore: cobertura del changeset y pytest en paralelo en la etapa unit (spec 046)`. Gate: `uv run ruff check && uv run ruff format --check && uv run pytest`.

## Verificación final y cierre

1. `python -m devtools test-runner --type=unit --git-mode=unmerged`, tres veces, con el tiempo de cada corrida (AC-5).
2. El último commit borra esta carpeta y su fila del índice (spec técnica: no toca `01-done/`). Un PR a `dev`, merge y `worktree close`.

## Estado

| Fase | Qué | Commit | Estado |
| :--- | :--- | :--- | :--- |
| F1 | C1 a C3 | - | PEN |
| FV | Verificación final | - | PEN |

## Matriz de verificación

| AC | Ciclo | Test | Verificación real |
| :--- | :--- | :--- | :--- |
| AC-1 | C1 | `test_ac1_coverage_only_of_the_scope` | Corrida de `unit` |
| AC-2 | C1 | `test_ac2_without_scope_no_coverage` | ídem |
| AC-3 | C2 | `test_ac3_workers_from_the_environment` | ídem |
| AC-4 | C3 | `test_ac4_the_api_fixture_isolates_the_engine_folders` | `--durations` de `test_engines.py` |
| AC-5 | FV | — | Tres corridas cronometradas |

## WARNING y PENDING

- WARNING: ninguna.
- PENDING: la que deje D-5, si aplica.
