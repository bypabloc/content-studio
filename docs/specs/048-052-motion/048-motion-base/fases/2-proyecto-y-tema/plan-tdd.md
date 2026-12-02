# Spec 048, fase 2: proyecto Remotion y tema violet-night

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `048-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-048/` o `tmp/spec-048/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: `server/motion/` con el tema violet-night, la composición `violet-night-catalog`, `catalog.json` y el validador de fuentes. **AC**: AC-4, AC-5. **Depende de**: fase 1 (el lock se genera con el Node de la receta).

## Ciclos TDD

Ordenados por dependencia. La numeración de ciclos es global a la spec; todo AC queda cubierto por al menos un ciclo.

#### Ciclo C4: validador de fuentes de motion [AC-4]

- **RED**: `tests/validators/test_motion_sources.py::test_ac4_forbidden_patterns` con fuentes falsas en `tmp_path` (una por patrón) y `test_ac4_theme_is_clean` sobre `server/motion/src/`
  - WHEN una fuente usa `Math.random`, `@keyframes`, `animation:`, `transition:`, `setTimeout`, `setInterval` o un hex fuera de `tokens.ts` THEN el chequeo devuelve archivo y línea; el tema real pasa [AC-4].
  - Falla por el motivo esperado, no por setup.
- **GREEN**: `tests/validators/test_motion_sources.py` (función `offenses(root)` y los dos tests) y el tema de 02 §4.3. Verify: `uv run pytest tests/validators/test_motion_sources.py -q`.
- **REFACTOR**: si `offenses` crece, se queda en el test (no hay otro uso).

#### Ciclo C5: catálogo versionado [AC-5]

- **RED**: `server/tests/unit/src/content_studio/motion/test_catalog.py::test_ac5_catalog_shape` y `server/tests/integration/test_motion.py::test_ac5_catalog_in_sync` (`@pytest.mark.local`: salta con aviso si el motor no está)
  - WHEN se lee `catalog.json` THEN cumple la forma de AC-5; con el motor, `node scripts/catalog.mjs --check` sale con 0 [AC-5].
  - Falla por el motivo esperado, no por setup.
- **GREEN**: `content_studio/motion/catalog.py`, `server/motion/scripts/catalog.mjs`, `Root.tsx` con `violet-night-catalog`. Verify: `uv run pytest server/tests/unit/src/content_studio/motion -q`.
- **REFACTOR**: ninguno.

## Matriz e2e

No aplica.
