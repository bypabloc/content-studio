# Spec 050, fase 1: subtítulos y beats

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `050-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-050/` o `tmp/spec-050/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: `track.py` convierte `words.json` en fragmentos de subtítulo y beats en cuadros. **AC**: AC-1, AC-2. **Depende de**: nada.

## Ciclos TDD

Ordenados por dependencia. La numeración de ciclos es global a la spec; todo AC queda cubierto por al menos un ciclo.

#### Ciclo C1: fragmentos de subtítulo [AC-1]

- **RED**: `server/tests/unit/src/content_studio/motion/test_track.py::test_ac1_caption_chunks` con un `words.json` de 10 palabras escrito en el test (con coma, punto y una palabra clave)
  - WHEN `captions(...)` THEN fragmentos con los límites, cortes, `at`/`until`, asteriscos y sin superposición de AC-1 [AC-1].
  - Falla por el motivo esperado, no por setup.
- **GREEN**: `server/src/content_studio/motion/track.py` (`words`, `captions`, `normal`). Verify: `uv run pytest server/tests/unit/src/content_studio/motion/test_track.py -q`.
- **REFACTOR**: ninguno.

#### Ciclo C2: beats anclados a palabras [AC-2]

- **RED**: `server/tests/unit/src/content_studio/motion/test_track.py::test_ac2_beats_on_words` y `test_ac2_beat_text_missing`
  - WHEN beats por índice y por texto («Motión» encuentra «motion») THEN `at` y `until` correctos; un texto ausente THEN `beat_word_not_found` [AC-2].
  - Falla por el motivo esperado, no por setup.
- **GREEN**: `track.beats`. Verify: `uv run pytest server/tests/unit/src/content_studio/motion/test_track.py -q`.
- **REFACTOR**: ninguno.

## Matriz e2e

No aplica.
