# Spec 049, fase 1: medición

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `049-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-049/` o `tmp/spec-049/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: paleta, cortes, eventos de sonido y comandos de hojas y tiras, cada uno probado sin ffmpeg real. **AC**: AC-1, AC-2, AC-3, AC-4. **Depende de**: nada.

## Ciclos TDD

Ordenados por dependencia. La numeración de ciclos es global a la spec; todo AC queda cubierto por al menos un ciclo.

#### Ciclo C1: paleta por k-means [AC-1]

- **RED**: `server/tests/unit/src/content_studio/motion/test_palette.py::test_ac1_kmeans_palette` (doctest en `kmeans` para el caso de un color)
  - WHEN recibe 60/30/10 de tres colores THEN devuelve esos colores con su `share` y es determinista [AC-1].
  - Falla por el motivo esperado, no por setup.
- **GREEN**: `server/src/content_studio/motion/palette.py` (02 §4.1). Verify: `uv run pytest server/tests/unit/src/content_studio/motion/test_palette.py -q`.
- **REFACTOR**: ninguno.

#### Ciclo C2: cortes y escenas [AC-2]

- **RED**: `server/tests/unit/src/content_studio/motion/test_cuts.py::test_ac2_parse_scene_cuts` con una salida grabada de showinfo en el test
  - WHEN `parse` y `scenes` la leen THEN dan cortes y escenas en segundos y cuadros [AC-2].
  - Falla por el motivo esperado, no por setup.
- **GREEN**: `server/src/content_studio/motion/cuts.py` (02 §4.2). Verify: `uv run pytest server/tests/unit/src/content_studio/motion/test_cuts.py -q`.
- **REFACTOR**: ninguno.

#### Ciclo C3: eventos de sonido [AC-3]

- **RED**: `server/tests/unit/src/content_studio/motion/test_audio_events.py::test_ac3_events_and_classes` con ventanas sintéticas (un clic, un pop, un whoosh, un riser y un tono sobre un fondo de -50 dB) y `test_ac3_parse_ametadata` con texto grabado
  - WHEN `detect` las recibe THEN cada evento tiene inicio y duración ±10 ms y su clase [AC-3].
  - Falla por el motivo esperado, no por setup.
- **GREEN**: `server/src/content_studio/motion/audio_events.py` (02 §4.3). Verify: `uv run pytest server/tests/unit/src/content_studio/motion/test_audio_events.py -q`.
- **REFACTOR**: ninguno.

#### Ciclo C4: hojas de contacto y tiras [AC-4]

- **RED**: `server/tests/unit/src/content_studio/motion/test_sheets.py::test_ac4_sheet_and_strip_commands`
  - WHEN un video de 40 s con cortes en 5 y 10 s THEN hay 3 comandos de hoja y 2 de tira con los filtros y tiempos de 02 §4.4 [AC-4].
  - Falla por el motivo esperado, no por setup.
- **GREEN**: `server/src/content_studio/motion/sheets.py`. Verify: `uv run pytest server/tests/unit/src/content_studio/motion/test_sheets.py -q`.
- **REFACTOR**: ninguno.

## Matriz e2e

No aplica.
