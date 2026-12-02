# Spec 047: voz desde audio libre (la toma importada con su transcripción y tramos sugeridos)

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../process/WARNING/README.md) (ficha `047-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-047/` o `tmp/spec-047/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

| Campo | Valor |
| :--- | :--- |
| Tipo | feature |
| Escala | Medium (7 archivos de código) |
| Rama | `feature/047-voz-desde-audio-libre` desde `origin/dev`, en `../content-studio-worktrees/047-voz-desde-audio-libre/` |
| Depende de | ninguna |
| Origen | Pedido del usuario («clonar voces sin leer un guion») · [`docs/research/narracion-clonacion/`](../../research/narracion-clonacion/README.md) §6 |

## Objetivo

Clonar una voz desde un audio o un video donde la persona habla libre (un podcast, una charla), sin que lea el guion del kit. La toma importada se transcribe y esa transcripción es su referencia, y la app sugiere los mejores tramos de 8 a 12 s del archivo.

## Cuándo leer cada archivo

| Archivo | Qué trae | Cuándo leer |
| :--- | :--- | :--- |
| [01-contexto-y-decision.md](01-contexto-y-decision.md) | Hallazgos, decisiones, fuera de alcance, AC | Primero |
| [02-diseno.md](02-diseno.md) | Flujo, API, datos en disco y textos | Antes de la fase 1 |
| [fases/1-server/](fases/1-server/plan-tdd.md) | Transcripción de la toma importada y tramos sugeridos | Fase 1 |
| [fases/2-client/](fases/2-client/plan-tdd.md) | «Sugerir tramos» en Importar | Fase 2 |
| [03-verificacion-final.md](03-verificacion-final.md) | Batería, corrida real, cierre y PR | Al final |

## Estado por fase

| Fase | Qué | Ciclos | AC | Commit | Estado |
| :--- | :--- | :--- | :--- | :--- | :--- |
| F1 | [Server](fases/1-server/plan-tdd.md) | C1 a C4 | AC-1 a AC-5 | - | PEN |
| F2 | [Client](fases/2-client/plan-tdd.md) | C5 | AC-6 | - | PEN |
| FV | [Verificación final](03-verificacion-final.md) | - | todos | - | PEN |

## Decisiones cerradas (no reabrir)

1. **D-1**: el chequeo de una toma importada la transcribe con whisper y guarda lo que oye en `takes/<estilo>/<n>.txt`; no la compara con el guion del kit (agente, 2026-12-01).
2. **D-2**: `choose` escribe como `<estilo>.txt` la transcripción de la toma si existe; si no, el guion del kit. La referencia reemplazada pasa a `takes/` con su `.txt`.
3. **D-3**: los tramos se sugieren con una función pura sobre el `words.json` de un trabajo `transcribe` que ya existe; no hay trabajo nuevo.
4. **D-4**: la duración de una toma importada se mide contra el rango de importar (8 a 12 s), no contra el del estilo.

## Reglas críticas

- Solo lo que piden los AC; nada de «Fuera de alcance».
- Cada `.py` de fuente en 300 líneas o menos; tests en 800.
- Textos visibles en los tres catálogos `messages/{es,en,pt}.json`; identificadores en inglés.
- La transcripción usa la GPU: corre en la cola con el candado (recurso `gpu`).
- Las pruebas reales usan un perfil nuevo (`spec-047`), nunca uno del usuario.

## Matriz de verificación

| AC | Fase | Ciclo | Test | Verificación real |
| :--- | :--- | :--- | :--- | :--- |
| AC-1 | F1 | C1 | `server/tests/integration/test_bugs.py::test_spec047_imported_take_is_not_referenced_with_the_kit_script` | Corrida real (03 §2) |
| AC-2 | F1 | C2 | `server/tests/unit/src/content_studio/services/test_voice_check.py::test_ac2_imported_take_saves_what_whisper_heard` | ídem |
| AC-3 | F1 | C1 | `server/tests/unit/src/content_studio/narration/test_profile_takes.py::test_ac3_choose_writes_the_take_transcript` | ídem |
| AC-4 | F1 | C3 | `server/tests/unit/src/content_studio/narration/test_span_suggest.py` | ídem |
| AC-5 | F1 | C4 | `server/tests/unit/src/content_studio/api/routes/test_voices_import.py::test_ac5_suggest_returns_spans_of_a_done_transcription` | ídem |
| AC-6 | F2 | C5 | `client/tests/unit/src/features/recording/ImportReference.test.tsx` y `tests/e2e/voices/happy-import-suggest.e2e.ts` | e2e |

## WARNING y PENDING

- WARNING: ninguna prevista.
- PENDING: ninguna prevista.
