# Spec 051, fase 1: caché, cuadros fijos y ruta

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `051-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-051/` o `tmp/spec-051/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: el server sirve las composiciones y renderiza cuadros fijos rápido. **AC**: AC-1, AC-2, AC-3. **Depende de**: nada.

## Ciclos TDD

Ordenados por dependencia. La numeración de ciclos es global a la spec; todo AC queda cubierto por al menos un ciclo.

#### Ciclo C1: caché del bundle [AC-1]

- **RED**: `server/tests/unit/src/content_studio/motion/test_bundle_cache.py::test_ac1_cache_key_and_reuse` (carpetas falsas en `tmp_path`)
  - WHEN la clave se calcula sin cambios, con un cambio en `src/` y en el lock THEN igual, distinta y distinta; con la carpeta presente, `render_main` pasa `--bundle` [AC-1].
  - Falla por el motivo esperado, no por setup.
- **GREEN**: `motion/bundle_cache.py`, `render_main.py` y `server/motion/scripts/render.mjs` (`--bundle`, `--bundle-out`). Verify: `uv run pytest server/tests/unit/src/content_studio/motion -q`.
- **REFACTOR**: ninguno.

#### Ciclo C2: trabajo motion.still [AC-2]

- **RED**: `server/tests/unit/src/content_studio/services/test_motion_still.py::test_ac2_still_job`
  - WHEN `frames` fuera de la duración THEN `invalid_still_frames`; WHEN válido THEN `build_command` trae `--still` y `result` lista los PNG [AC-2].
  - Falla por el motivo esperado, no por setup.
- **GREEN**: `services/motion_still.py` y su línea en `SERVICES`; `render.mjs` con `renderStill`. Verify: `uv run pytest server/tests/unit/src/content_studio/services/test_motion_still.py -q`.
- **REFACTOR**: ninguno.

#### Ciclo C3: ruta de composiciones [AC-3]

- **RED**: `server/tests/unit/src/content_studio/api/test_motion_routes.py::test_ac3_compositions_route` (cliente de pruebas de FastAPI, como los otros tests de rutas)
  - WHEN `GET /motion/compositions` con el motor presente y ausente THEN la forma de AC-3 y `engine_ready` correcto [AC-3].
  - Falla por el motivo esperado, no por setup.
- **GREEN**: `api/routes/motion.py` y su registro; `bun run --cwd client gen:api`. Verify: `uv run pytest server/tests/unit/src/content_studio/api -q`.
- **REFACTOR**: ninguno.

## Matriz e2e

No aplica.
