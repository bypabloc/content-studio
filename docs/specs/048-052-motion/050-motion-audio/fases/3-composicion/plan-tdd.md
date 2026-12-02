# Spec 050, fase 3: composición violet-night-narrated

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `050-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-050/` o `tmp/spec-050/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: la composición dibuja intro, beats, subtítulos, audio y firma. **AC**: AC-5. **Depende de**: fase 2.

## Ciclos TDD

Ordenados por dependencia. La numeración de ciclos es global a la spec; todo AC queda cubierto por al menos un ciclo.

#### Ciclo C5: entrada del catálogo [AC-5]

- **RED**: `server/tests/unit/src/content_studio/motion/test_catalog.py::test_ac5_narrated_entry` y, con `-m local`, `server/tests/integration/test_motion.py::test_ac5_catalog_in_sync`
  - WHEN se lee `catalog.json` THEN `violet-night-narrated` cumple AC-5 [AC-5].
  - Falla por el motivo esperado, no por setup.
- **GREEN**: `server/motion/src/compositions/VioletNightNarrated.tsx`, `Root.tsx`, `catalog.json` regenerado. Verify: `uv run pytest server/tests/unit/src/content_studio/motion/test_catalog.py tests/validators/test_motion_sources.py -q`.
- **REFACTOR**: ninguno.

## Matriz e2e

No aplica.
