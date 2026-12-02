# Spec 049, fase 2: servicio y CLI

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `049-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-049/` o `tmp/spec-049/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: `studio motion analyze` (trabajo), `motion pick` y `motion compare`. **AC**: AC-5, AC-6, AC-7. **Depende de**: fase 1.

## Ciclos TDD

Ordenados por dependencia. La numeración de ciclos es global a la spec; todo AC queda cubierto por al menos un ciclo.

#### Ciclo C5: trabajo motion.analyze y ficha [AC-5]

- **RED**: `server/tests/unit/src/content_studio/services/test_motion_analyze.py::test_ac5_analyze_outputs` (ffmpeg simulado que devuelve salidas grabadas y escribe PNG vacíos) y `test_ac5_video_without_audio`
  - WHEN corre `analyze_main.main` THEN la carpeta tiene los seis tipos de archivo y `ficha.md` con paleta, escenas y sonido llenos; sin audio, lista vacía y aviso en la ficha [AC-5].
  - Falla por el motivo esperado, no por setup.
- **GREEN**: `motion/analyze_main.py`, `services/motion_analyze.py` y su línea en `SERVICES`, `motion analyze` en `cli/motion.py`. Verify: `uv run pytest server/tests/unit/src/content_studio/services/test_motion_analyze.py -q`.
- **REFACTOR**: si `analyze_main.py` se acerca a 300 líneas, la plantilla de la ficha pasa a `motion/ficha.py`.

#### Ciclo C6: pick [AC-6]

- **RED**: `server/tests/unit/src/content_studio/motion/test_pick.py::test_ac6_pick_pixels` con un video de 4 cuadros de colores generado por ffmpeg en `tmp_path` (`color=c=#8985CB:s=64x64`)
  - WHEN `pick` lee dos puntos THEN da el hex exacto; un punto fuera THEN `pick_out_of_frame` [AC-6].
  - Falla por el motivo esperado, no por setup.
- **GREEN**: `motion/pick.py` y `motion pick` en `cli/motion.py`. Verify: `uv run pytest server/tests/unit/src/content_studio/motion/test_pick.py -q`.
- **REFACTOR**: ninguno.

#### Ciclo C7: compare [AC-7]

- **RED**: `server/tests/unit/src/content_studio/motion/test_compare.py::test_ac7_compare_folders` con dos carpetas falsas
  - WHEN `compare` las lee THEN da el más cercano con ΔE (0 para colores iguales; `#000000` contra `#FFFFFF` da 100) y el cociente de escenas [AC-7].
  - Falla por el motivo esperado, no por setup.
- **GREEN**: `motion/compare.py` y `motion compare` en `cli/motion.py`; textos de 02 §5. Verify: `uv run pytest server/tests/unit/src/content_studio/motion/test_compare.py -q`.
- **REFACTOR**: ninguno.

## Matriz e2e

No aplica.
