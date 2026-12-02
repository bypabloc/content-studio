# Spec 054, fase 1: server

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../process/WARNING/README.md) (ficha `054-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-054/` o `tmp/spec-054/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: la narración lee con el léxico. **AC**: AC-1 a AC-4. **Depende de**: nada.

## Ciclos TDD

#### Ciclo C1: `lexicon.apply` [AC-1]

- **RED**: `server/tests/unit/src/content_studio/narration/test_lexicon.py` (palabra completa, mayúsculas, marcas, la más larga primero, vacío).
- **GREEN**: `server/src/content_studio/narration/lexicon.py`.

#### Ciclo C2: el léxico en el trabajo [AC-2]

- **RED**: `server/tests/unit/src/content_studio/services/test_narration.py::test_ac2_the_lexicon_setting_reaches_the_job_and_the_command`.
- **GREEN**: `services/narration.prepare` y `build_command`; `--lexicon` en `narration/parser.py`.

#### Ciclo C3: `spoken` en los bloques y en la evaluación [AC-3, AC-4]

- **RED**: `test_blocks.py::test_ac3_the_engine_gets_the_spoken_text`, `test_pipeline.py` o `test_lexicon.py::test_ac3_segments_keep_text_and_spoken` y `evaluation/test_review.py::test_ac4_review_compares_against_spoken`.
- **GREEN**: `lexicon.speak(secs, entries)`, `pipeline.narrate(..., lexicon=)`, `tts.main`, `blocks.prepare_blocks` y `review.review`.

## Matriz e2e

No aplica.
