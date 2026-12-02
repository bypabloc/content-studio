# Velocidad del flujo de desarrollo y pruebas (diciembre de 2026)

Investigación del 2026-12-01, con mediciones en este equipo (Windows 11, Python 3.15.2, coverage 7.17.5 y pytest 9). El pre-push tarda unos 6 minutos o más, y GitHub llega a cortar el SSH.

## 1. Medido aquí (2026-12-01, worktree limpio de `origin/dev`, 2.699 tests)

| Corrida | Tiempo | Resultado |
| :--- | :--- | :--- |
| `pytest` con `--cov` de todo `server/src` y `devtools`, en serie (lo que hace la etapa `unit`) | **7 min 09 s** | Todo pasa |
| Lo mismo con `pytest-xdist -n 4` | 4 min 51 s | **2 fallos** que en serie pasan |
| Lo mismo con `-n 6 --dist worksteal` | 4 min 49 s | Todo pasa |
| Sin cobertura, `-n 6 --dist worksteal` | **1 min 37 s** | 1 fallo intermitente |

**Lecturas**:

* **La cobertura triplica el tiempo**, aunque coverage ya usa `sys.monitoring` (`Using sysmon because SYSMON_DEFAULT is set`, el default desde 3.14). `COVERAGE_CORE=sysmon` no agrega nada en 3.15.
* La etapa `unit` mide la cobertura de **todo** el código, pero solo exige el 80 % a los archivos del changeset (`devtools/test_runner/unit.py`, `check_coverage`). Con `sys.monitoring`, el código fuera de `--cov` no se instrumenta. Medir solo los archivos del changeset debería acercar la corrida a la de sin cobertura.
* Correr en paralelo expone tests que dependen del orden o de recursos compartidos: `mix/test_render.py::test_sidechain_mode_renders_the_mix_length_at_the_target_loudness` y `.claude/hooks/tests/test_hooks.py::test_prepare_commit_msg_removes_attribution_and_pre_push_protects_main`. Según `testing.md`, un test intermitente es un fallo.
* Los tres tests más lentos llaman a `GET /engines`: 25 s, 22 s y 9 s (`api/routes/test_engines.py`). La lista de motores tarda en la app lo mismo que en el test. Ese costo también lo paga el usuario en Ajustes > Motores.

## 2. Herramientas revisadas

| Opción | Lectura |
| :--- | :--- |
| `pytest-xdist` (3.8, MIT) | `--dist worksteal` equilibra duraciones desiguales; arrancar los workers en Windows cuesta segundos. Sirve si los tests son independientes |
| `pytest-testmon` y `pytest-impacted` | Eligen los tests por cobertura o por imports. Con el pre-push como única red, el riesgo de saltar un test no compensa mientras la suite completa quepa en 2 o 3 minutos |
| `pytest-picked` | Solo los archivos cambiados, sin dependencias: falsos negativos |
| `COVERAGE_CORE=sysmon` | Ya es el default en 3.14 o más |
| Vitest | `forks` es el default desde la 2.0; no hay motivo para cambiarlo sin medir |
| Playwright | `fullyParallel` reparte por test; `workers` ya sale de `CS_TEST_WORKERS` |
| sccache | No cachea crates incrementales ni el binario final de Tauri, y el target de Cargo ya se comparte entre worktrees: poco valor |
| prek | Reemplaza el framework pre-commit, que este repo no usa (`.git-hooks/`) |

## 3. Propuesta para content-studio

| Prioridad | Qué | Medición esperada | Estado |
| :--- | :--- | :--- | :--- |
| 1 | **Cobertura solo de los archivos del changeset** en la etapa `unit` (la línea base completa sigue con `--write-baseline`) | De 7 min a cerca de 2 min | Hecho en la spec 046: la etapa `unit` tarda ~58 s |
| 2 | **`pytest-xdist` en la etapa `unit`** con los workers de `CS_TEST_WORKERS` y `--dist worksteal`, tras corregir los tests que fallan en paralelo | Hasta 1 min 37 s | Hecho en la spec 046 (con `tmp/spelling/` por corrida, que fallaba en paralelo) |
| 3 | **`GET /engines` más rápido**: ubicar qué recorre o qué lanza (25 s en el test) y cachearlo o evitarlo | Segundos menos en cada test | Hecho en la spec 046 para los tests: el fixture `api` aísla los venvs externos. En la app, la primera lista mide los venvs externos (solo en desarrollo) |
| 4 | Sello por árbol (no repetir en el pre-push lo que ya pasó) | — | Descartado por ahora: con 1 y 2 el pre-push debería quedar bajo el umbral del corte SSH |

## Fuentes

* [coverage.py: cambios](https://coverage.readthedocs.io/en/7.14.3/changes.html) (sysmon es el default desde la 7.9.1 en 3.14 o más)
* [pytest-xdist: distribución](https://pytest-xdist.readthedocs.io/en/stable/distribution.html)
* [pytest-testmon](https://github.com/tarpas/pytest-testmon), [pytest-impacted](https://pypi.org/project/pytest-impacted/)
* [Vitest: pool](https://v4.vitest.dev/config/pool), [Playwright: sharding](https://playwright.dev/docs/test-sharding), [sccache](https://github.com/mozilla/sccache)
