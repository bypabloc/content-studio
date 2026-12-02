# Spec 050: motion con narración, música y subtítulos por palabra

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `050-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-050/` o `tmp/spec-050/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

| Campo | Valor |
| :--- | :--- |
| Tipo | feature |
| Escala | Medium (6–10 archivos) |
| Rama | `feature/050-motion-audio` desde `origin/dev`, en `../content-studio-worktrees/050-motion-audio/` |
| Depende de | `048-motion-base` (comprobada en la Precondición de 01) |
| Origen | Pedido del usuario · [`docs/research/remotion-video/05-casos-de-uso.md`](../../../research/remotion-video/05-casos-de-uso.md) |

## Objetivo

Que un video de motion lleve la narración y la música que genera content-studio, con subtítulos y animaciones que caen en la palabra exacta, y salga a -14 LUFS: el hueco de sonoridad (~-19 LUFS con solo SFX) que dejó el caso de la guía.

## Cuándo leer cada archivo

| Archivo | Qué trae | Cuándo leer |
| :--- | :--- | :--- |
| [01-contexto-y-decision.md](01-contexto-y-decision.md) | Precondición, hallazgos, decisiones, AC, debe sonar | Primero |
| [02-diseno.md](02-diseno.md) | Pista de subtítulos y beats, parámetros, composición | Antes de la primera fase |
| [fases/1-pista/](fases/1-pista/plan-tdd.md) | Subtítulos y beats desde `words.json` | Al implementar la fase 1 |
| [fases/2-servicio/](fases/2-servicio/plan-tdd.md) | Parámetros de audio, copia de medios y normalización | Al implementar la fase 2 |
| [fases/3-composicion/](fases/3-composicion/plan-tdd.md) | `violet-night-narrated` | Al implementar la fase 3 |
| [03-verificacion-final.md](03-verificacion-final.md) | Corrida real con narración y música, mediciones y escucha | Con todos los commits hechos |

## Estado por fase

| Fase | Qué | Ciclos | AC | Commit | Estado |
| :--- | :--- | :--- | :--- | :--- | :--- |
| F1 | [Pista](fases/1-pista/plan-tdd.md) | C1, C2 | AC-1, AC-2 | 1b94ad6d | IMP |
| F2 | [Servicio](fases/2-servicio/plan-tdd.md) | C3, C4 | AC-3, AC-4 | 379c3dd9 | IMP |
| F3 | [Composición](fases/3-composicion/plan-tdd.md) | C5 | AC-5 | 26fce221 | IMP |
| FV | [Verificación final](03-verificacion-final.md) | - | todos (AC-6 aquí) | 26fce221 | IMP |

## Decisiones cerradas (no reabrir)

1. **D-1**: los subtítulos y los beats se calculan en Python desde el `words.json` de `transcribe`; la composición solo los dibuja.
2. **D-2**: la transcripción no corre dentro de `motion.render`: se pasa `--words` (de un trabajo `transcribe`) y el trabajo sigue siendo de CPU.
3. **D-3**: la mezcla final se normaliza con `media.normalize` al preset `youtube` (-14 LUFS), copiando el video.
4. **D-4**: la música va a volumen fijo (0,18 por defecto) con fundidos de 1 s; sin ducking.
5. **D-5**: los medios se copian a `public/media/` del trabajo y se leen con `staticFile`.
6. **D-6**: el catálogo declara `requires` por composición (`narration`, `words`) y `validate` lo exige.

## Reglas críticas

- Solo lo que piden los AC; nada de «Fuera de alcance».
- La música es siempre instrumental: la spec no genera música; usa la que el usuario ya hizo con `studio music`.
- No se tocan las salidas existentes de `out/narration/` ni `out/music/`: se copian.
- Cada `.py`, `.ts` y `.tsx` de fuente en 300 líneas o menos; textos visibles en los tres catálogos.
- Lo que carga un modelo (TTS, música, transcripción) va con el turno de la GPU; `studio` lo toma solo.

## Matriz de verificación

| AC | Fase | Ciclo | Test | Verificación real |
| :--- | :--- | :--- | :--- | :--- |
| AC-1 | F1 | C1 | `server/tests/unit/src/content_studio/motion/test_track.py::test_ac1_caption_chunks` | subtítulos en la hoja de contacto |
| AC-2 | F1 | C2 | `server/tests/unit/src/content_studio/motion/test_track.py::test_ac2_beats_on_words` | cuadro fijo en la palabra del beat |
| AC-3 | F2 | C3 | `server/tests/unit/src/content_studio/services/test_motion_render.py::test_ac3_audio_params` | caso de error del CLI |
| AC-4 | F2 | C4 | `server/tests/unit/src/content_studio/motion/test_render_main.py::test_ac4_media_and_normalize` | `params.json` y `public/media/` del trabajo |
| AC-5 | F3 | C5 | `server/tests/unit/src/content_studio/motion/test_catalog.py::test_ac5_narrated_entry` | `uv run studio motion list` |
| AC-6 | FV | - | solo la corrida real | duración, LUFS, pico, espectrograma con `image-reader` y escucha |

## WARNING y PENDING

- WARNING: `050-motion-audio.md` (volumen de música y reglas de corte de subtítulos elegidas).
- PENDING: ninguna prevista.
