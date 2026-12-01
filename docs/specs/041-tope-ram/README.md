# 041: tope de RAM de 8 GB para las pruebas de devtools

| Campo | Valor |
| :--- | :--- |
| Tipo | chore |
| Escala | Small (`devtools/mem_cap.py`, `devtools/__main__.py`, `client/vite.config.ts`, `tests/e2e/playwright.config.ts`) |
| Rama | `chore/041-tope-ram` |
| Referencia | `devtools/shared/mem-cap.ts` y `devtools/test-runner/worker-plan.ts` de tilinela (`systemd-run` con `MemoryMax`) |

## Decisiones (del usuario, 2026-12-01)

* **D-1** 8 GB por defecto y como máximo; `--mem-cap` solo lo baja. Subirlo lo autoriza el usuario. Descartado: 16 GB de tilinela.
* **D-2** Solo los comandos de prueba de devtools: `test-runner` y `app-check` (los hooks de git pasan por `test-runner`). Descartado: los trabajos de `studio`, que cargan modelos.
* **D-3** Workers calculados: 1 GB por worker tras 2 GB de reserva, la mitad de las CPU y 6 como máximo, en `CS_TEST_WORKERS`. Descartado: un número fijo.
* **D-4** Al llegar al tope, aviso y exit 1. Descartado: matar el grupo de procesos (`KILL_ON_JOB_CLOSE`).
* **D-5** Job Object de Windows con `JobMemoryLimit` sobre la memoria comprometida, con `ctypes` (stdlib). Descartado: `psutil` (dependencia nueva) y sondear la RSS.

## Fuera de alcance

La CI de Linux corre sin tope (`systemd-run` no está en el runner de GitHub y la CI solo corre en PR ajenos). Un server que `app-check` deje en marcha sigue dentro del job de esa corrida hasta que termina.

## AC

| AC | Criterio | Test |
| :--- | :--- | :--- |
| AC-1 | Sin flag, el tope es 8 GB; `--mem-cap` sale de los argumentos | `test_ac1_default_cap_is_8_gb_and_flag_is_removed` |
| AC-2 | WHEN `--mem-cap` > 8 THEN exit 2 con «Ask the user…» | `test_ac2_*`, `test_ac5_bad_flag_exits_2` |
| AC-3 | Los workers caben en el tope | `test_ac3_workers_fit_in_the_cap` |
| AC-4 | Un hijo con tope de 1 GB no reserva 1,5 GB y el pico llega al tope | `test_ac4_*` (Windows) |
| AC-5 | Si el job llega al tope, aviso y exit 1; un devtools anidado no crea otro job | `test_ac5_*` |
| AC-6 | `test-runner` y `app-check` pasan por el tope | `test_ac6_test_commands_run_under_the_ram_cap` |

## Verificación

* `uv run pytest devtools/tests/unit/test_mem_cap.py devtools/tests/unit/test___main__.py`: 21 en verde.
* `python -m devtools test-runner --type=all` con el tope de 8 GB: todas las etapas en verde.
* `python -m devtools test-runner --mem-cap=12 --type=lint`: exit 2, «Ask the user to authorize a higher cap first.»
