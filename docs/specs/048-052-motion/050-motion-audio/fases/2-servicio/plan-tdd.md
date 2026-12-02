# Spec 050, fase 2: parámetros de audio y normalización

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `050-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-050/` o `tmp/spec-050/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: `motion.render` acepta narración, palabras y música, y el resultado sale normalizado. **AC**: AC-3, AC-4. **Depende de**: fase 1.

## Ciclos TDD

Ordenados por dependencia. La numeración de ciclos es global a la spec; todo AC queda cubierto por al menos un ciclo.

#### Ciclo C3: validar los parámetros de audio [AC-3]

- **RED**: `server/tests/unit/src/content_studio/services/test_motion_render.py::test_ac3_audio_params` (catálogo falso con `requires`)
  - WHEN cada caso inválido de AC-3 THEN su código; WHEN es válido THEN `build_command` trae los cuatro flags [AC-3].
  - Falla por el motivo esperado, no por setup.
- **GREEN**: `services/motion_render.py`, `cli/motion.py` (flags) y los textos de 02 §5. Verify: `uv run pytest server/tests/unit/src/content_studio/services/test_motion_render.py -q`.
- **REFACTOR**: ninguno.

#### Ciclo C4: medios, props y normalización [AC-4]

- **RED**: `server/tests/unit/src/content_studio/motion/test_render_main.py::test_ac4_media_and_normalize` (Node falso que guarda las props que recibe; `normalize.normalize` simulado)
  - WHEN corre `render_main.main` THEN `public/media/` tiene los medios, las props traen lo de 02 §3 con `durationInFrames` correcto, y `normalize` se llamó con -14 antes de `result.json` [AC-4].
  - Falla por el motivo esperado, no por setup.
- **GREEN**: `motion/render_main.py`. Verify: `uv run pytest server/tests/unit/src/content_studio/motion/test_render_main.py -q`.
- **REFACTOR**: si `render_main.py` se acerca a 300 líneas, la preparación de props pasa a `motion/props.py`.

## Matriz e2e

No aplica.
