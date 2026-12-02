# Spec 048, fase 1: receta y licencia

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `048-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-048/` o `tmp/spec-048/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: la receta `remotion` valida, el paso `npm` se ejecuta y la instalación exige aceptar la licencia. **AC**: AC-1, AC-2, AC-3. **Depende de**: nada.

## Ciclos TDD

Ordenados por dependencia. La numeración de ciclos es global a la spec; todo AC queda cubierto por al menos un ciclo.

#### Ciclo C1: familia motion, paso npm y accept_license [AC-1]

- **RED**: `server/tests/unit/src/content_studio/engines/test_recipes.py::test_ac1_motion_family_and_npm_step`
  - WHEN se carga `remotion.json` THEN `family == "motion"`, `accept_license is True` y hay un paso `npm`; WHEN el paso `npm` trae `"extra": 1` o `"into": "../x"` THEN `ValueError` [AC-1].
  - Falla por el motivo esperado, no por setup.
- **GREEN**: `engines/recipes.py`: familia `motion`, `STEP_FIELDS["npm"]` y `Recipe.accept_license`; `engines/recipes/remotion.json` (02 §3). Verify: `uv run pytest server/tests/unit/src/content_studio/engines/test_recipes.py -q`.
- **REFACTOR**: ninguno.

#### Ciclo C2: ejecutar el paso npm [AC-2]

- **RED**: `server/tests/unit/src/content_studio/engines/test_steps.py::test_ac2_npm_step_runs_ci_and_browser` (con `subprocess.run` simulado y un `server/motion/` falso en `tmp_path`)
  - WHEN `execute_step` corre el paso `npm` THEN copia los dos archivos del proyecto a `<familia>/app/` y llama, en orden, a `[node, npm-cli.js, "ci", "--no-audit", "--no-fund"]` y `[node, ".../remotion-cli.js", "browser", "ensure"]` con `cwd` en `app/` y sin `HF_TOKEN` en el entorno [AC-2].
  - Falla por el motivo esperado, no por setup.
- **GREEN**: `engines/steps.py`: `_npm` y su rama en `execute_step`. Verify: `uv run pytest server/tests/unit/src/content_studio/engines/test_steps.py -q`.
- **REFACTOR**: ninguno.

#### Ciclo C3: licencia aceptada antes de instalar [AC-3]

- **RED**: `server/tests/unit/src/content_studio/engines/test_installer.py::test_ac3_remotion_requires_license` y `server/tests/unit/src/content_studio/cli/test_engines_cli.py::test_ac3_accept_license_flag` (o el archivo de tests de CLI de motores que ya exista)
  - Given el setting sin aceptar WHEN `check_license(conn, "remotion")` THEN `InstallError("engine_license_required")`; WHEN `studio engines install remotion --accept-license` THEN el setting queda en `True`; `list_engines` trae `accept_license` [AC-3].
  - Falla por el motivo esperado, no por setup.
- **GREEN**: `engines/installer.py` (`check_license`, `list_engines`), `cli/main.py` (flag), `api/routes/engines.py` (campo `accept_license` en la respuesta). Verify: `uv run pytest server/tests/unit/src/content_studio/engines -q`.
- **REFACTOR**: regenerar los tipos del client con `bun run --cwd client gen:api` si cambió el esquema de la API.

## Matriz e2e

No aplica.
