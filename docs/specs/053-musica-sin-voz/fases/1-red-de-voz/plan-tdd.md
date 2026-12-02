# Spec 053, fase 1: red de voz

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../process/WARNING/README.md) (ficha `053-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-053/` o `tmp/spec-053/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: ninguna pista sale con voz. **AC**: AC-1 a AC-4. **Depende de**: nada.

## Ciclos TDD

#### Ciclo C1: `evaluation.guard` [AC-1, AC-2]

- **RED**: `server/tests/unit/src/content_studio/music/test_evaluation.py`, con `measure`, `regenerate` y `strip` falsos: limpia de entrada; limpia al regenerar; con voz y limpia tras quitarla; con voz aun sin el stem; una pista que no existe no se quita.
- **GREEN**: `guard` y `remove_voice` en `music/evaluation.py`; `music_main.main` lo usa. Verify: `uv run pytest server/tests/unit/src/content_studio/music -q`.

#### Ciclo C2: `vocals_removed` [AC-3]

- **RED**: `test_manifest.py::test_ac3_a_track_without_its_voice_is_marked` y `client/tests/unit/src/features/music/MusicCompare.test.tsx` (el aviso).
- **GREEN**: `write_manifest(..., removed)`, `MusicCompare.tsx` y la clave `warning.music_vocals_removed` en los tres catálogos.

#### Ciclo C3: HeartMuLa con demucs [AC-4]

- **RED**: `server/tests/unit/src/content_studio/music/engines/test_registry.py::test_ac4_heartmula_evaluates_with_demucs` (registro y receta).
- **GREEN**: `registry.py` y `engines/recipes/heartmula.json`.

## Matriz e2e

No aplica: cambia un texto de «Comparar», cubierto por vitest.
