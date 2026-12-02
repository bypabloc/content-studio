# Spec 048, fase 4: servicio motion.render y CLI

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `048-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-048/` o `tmp/spec-048/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: `uv run studio motion render` encola `motion.render` y el trabajo deja el MP4 y su `result.json`. **AC**: AC-7, AC-8. **Depende de**: fases 1 a 3.

## Ciclos TDD

Ordenados por dependencia. La numeración de ciclos es global a la spec; todo AC queda cubierto por al menos un ciclo.

#### Ciclo C7: validate y build_command [AC-7]

- **RED**: `server/tests/unit/src/content_studio/services/test_motion_render.py::test_ac7_validate_and_command` (con `engine.ready` simulado)
  - WHEN `validate` recibe cada caso inválido de AC-7 THEN devuelve su código; WHEN es válido THEN `build_command` arma el comando de AC-7 [AC-7].
  - Falla por el motivo esperado, no por setup.
- **GREEN**: `services/motion_render.py`, `motion/engine.py`, su línea en `SERVICES`, `cli/motion.py` y su línea en `build_parser`; los textos de 02 §5 en los tres catálogos. Verify: `uv run pytest server/tests/unit/src/content_studio/services -q`.
- **REFACTOR**: ninguno.

#### Ciclo C8: render_main con avance y resultado [AC-8]

- **RED**: `server/tests/unit/src/content_studio/motion/test_render_main.py::test_ac8_progress_and_result` y `test_ac8_node_failure` (un `node` falso: un script de Python que imprime las líneas JSON de 02 §4.2 y crea el MP4 vacío)
  - WHEN corre `render_main.main` THEN `progress.emit` recibe el avance, existen el MP4 y `result.json` con sus campos y sale con 0; WHEN el falso sale con 1 THEN sale con 3 sin `result.json` [AC-8].
  - Falla por el motivo esperado, no por setup.
- **GREEN**: `server/src/content_studio/motion/render_main.py` (lee ancho, alto, fps y duración con `common/ffmpeg` o ffprobe). Verify: `uv run pytest server/tests/unit/src/content_studio/motion -q`.
- **REFACTOR**: ninguno.

## Matriz e2e

No aplica.
