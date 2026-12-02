# Spec 054: léxico de pronunciación (cómo se lee cada palabra)

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../process/WARNING/README.md) (ficha `054-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-054/` o `tmp/spec-054/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

| Campo | Valor |
| :--- | :--- |
| Tipo | feature |
| Escala | Medium (6 archivos de código) |
| Rama | `feature/054-lexico-pronunciacion` desde `origin/dev`, en `../content-studio-worktrees/054-lexico-pronunciacion/` |
| Depende de | ninguna |
| Origen | [`docs/research/narracion-clonacion/`](../../research/narracion-clonacion/README.md) §4 y §7 |

## Objetivo

Que el usuario diga una vez cómo se lee una palabra (una sigla, un nombre propio, un anglicismo) y que toda narración la lea así, sin reescribir cada guion.

## Cuándo leer cada archivo

| Archivo | Qué trae | Cuándo leer |
| :--- | :--- | :--- |
| [01-contexto-y-decision.md](01-contexto-y-decision.md) | Hallazgos, decisiones, fuera de alcance, AC | Primero |
| [fases/1-server/](fases/1-server/plan-tdd.md) | El léxico en la narración | Fase 1 |
| [fases/2-client/](fases/2-client/plan-tdd.md) | «Pronunciación» en Ajustes | Fase 2 |
| [03-verificacion-final.md](03-verificacion-final.md) | Batería, corrida real, cierre y PR | Al final |

## Estado por fase

| Fase | Qué | Ciclos | AC | Commit | Estado |
| :--- | :--- | :--- | :--- | :--- | :--- |
| F1 | [Server](fases/1-server/plan-tdd.md) | C1 a C3 | AC-1 a AC-4 | - | PEN |
| F2 | [Client](fases/2-client/plan-tdd.md) | C4 | AC-5 | - | PEN |
| FV | [Verificación final](03-verificacion-final.md) | - | todos | - | PEN |

## Decisiones cerradas (no reabrir)

1. **D-1**: el léxico es el ajuste `narration.lexicon` (`{palabra: lectura}`), uno por instalación (agente, 2026-12-01).
2. **D-2**: `services/narration.prepare` copia el léxico en los parámetros del trabajo, así `params.json` lo guarda y una toma regenerada lee igual.
3. **D-3**: cada segmento guarda `spoken` (el texto con el léxico); el motor y la evaluación usan `spoken`, y los subtítulos y la UI siguen con `text`.
4. **D-4**: se reemplaza la palabra completa, sin distinguir mayúsculas, la más larga primero y fuera de las marcas `[...]`.

## Reglas críticas

- Solo lo que piden los AC.
- `narration/lexicon.py` solo usa stdlib (corre en los venvs de los motores, con el piso de 3.11).
- Textos visibles en los tres catálogos.

## Matriz de verificación

| AC | Fase | Ciclo | Test | Verificación real |
| :--- | :--- | :--- | :--- | :--- |
| AC-1 | F1 | C1 | `server/tests/unit/src/content_studio/narration/test_lexicon.py` y doctests | — |
| AC-2 | F1 | C2 | `server/tests/unit/src/content_studio/services/test_narration.py::test_ac2_*` | `params.json` de la corrida |
| AC-3 | F1 | C3 | `server/tests/unit/src/content_studio/narration/test_blocks.py::test_ac3_*` | Corrida real con `--evaluate` |
| AC-4 | F1 | C3 | `server/tests/unit/src/content_studio/narration/evaluation/test_review.py::test_ac4_*` | ídem |
| AC-5 | F2 | C4 | `client/tests/unit/src/features/settings/LexiconSettings.test.tsx` y `tests/e2e/settings/happy-lexicon.e2e.ts` | e2e |

## WARNING y PENDING

- WARNING: ninguna prevista.
- PENDING: ninguna prevista.
