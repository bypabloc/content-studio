# Spec 047, fase 1: server

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../process/WARNING/README.md) (ficha `047-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-047/` o `tmp/spec-047/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: la toma importada queda con su transcripción y la API sugiere tramos. **AC**: AC-1 a AC-5. **Depende de**: nada.

## Ciclos TDD

#### Ciclo C1: la referencia con la transcripción de la toma [AC-1, AC-3]

- **RED**: `server/tests/integration/test_bugs.py::test_spec047_imported_take_is_not_referenced_with_the_kit_script` y `server/tests/unit/src/content_studio/narration/test_profile_takes.py::test_ac3_choose_writes_the_take_transcript` (con y sin `<n>.txt`, y la referencia reemplazada con su `.txt`).
- **GREEN**: `profile_takes.choose` y `trash`. Verify: `uv run pytest server/tests/unit/src/content_studio/narration/test_profile_takes.py -q`.

#### Ciclo C2: chequeo de una toma importada [AC-2]

- **RED**: `server/tests/unit/src/content_studio/services/test_voice_check.py::test_ac2_imported_take_saves_what_whisper_heard`.
- **GREEN**: `voice_check.check_take(imported=True)` y `main --imported`; `build_command` pasa `--imported`. Verify: `uv run pytest server/tests/unit/src/content_studio/services/test_voice_check.py -q`.

#### Ciclo C3: tramos sugeridos [AC-4]

- **RED**: `server/tests/unit/src/content_studio/narration/test_span_suggest.py` (duración, bordes entre palabras, pausas, hablantes, sin solapes, límite y orden).
- **GREEN**: `narration/span_suggest.py`. Verify: `uv run pytest server/tests/unit/src/content_studio/narration/test_span_suggest.py -q`.

#### Ciclo C4: la API [AC-5]

- **RED**: `server/tests/unit/src/content_studio/api/routes/test_voices_import.py::test_ac5_suggest_returns_spans_of_a_done_transcription` (y 404 y 409), y que la importación encola `voice.check` con `imported: true`.
- **GREEN**: `api/routes/voices_import.py`. Verify: `uv run pytest server/tests/unit/src/content_studio/api/routes/test_voices_import.py -q`.

## Matriz e2e

No aplica.
