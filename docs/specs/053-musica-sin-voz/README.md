# Spec 053: música sin voz (la red de seguridad de demucs en los dos motores)

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../process/WARNING/README.md) (ficha `053-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-053/` o `tmp/spec-053/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

| Campo | Valor |
| :--- | :--- |
| Tipo | feature |
| Escala | Small (5 archivos de código y una receta) |
| Rama | `feature/053-musica-sin-voz` desde `origin/dev`, en `../content-studio-worktrees/053-musica-sin-voz/` |
| Depende de | ninguna |
| Origen | [`docs/research/musica-instrumental/`](../../research/musica-instrumental/README.md) §4 y la WARNING [heartmula-canta](../../process/WARNING/heartmula-canta.md) |

## Objetivo

Que ninguna pista de música salga con voz. Si demucs oye una voz y regenerar no alcanza, la pista se entrega con el stem sin voz y un aviso, en vez de fallar el trabajo. HeartMuLa, que canta con cualquier prompt, también pasa por esa red.

## Cuándo leer cada archivo

| Archivo | Qué trae | Cuándo leer |
| :--- | :--- | :--- |
| [01-contexto-y-decision.md](01-contexto-y-decision.md) | Hallazgos, decisiones, fuera de alcance, AC y «debe sonar» | Primero |
| [fases/1-red-de-voz/](fases/1-red-de-voz/plan-tdd.md) | Ciclos, archivos y commit | Al implementar |
| [03-verificacion-final.md](03-verificacion-final.md) | Batería, corrida real con HeartMuLa, cierre y PR | Al final |

## Estado por fase

| Fase | Qué | Ciclos | AC | Commit | Estado |
| :--- | :--- | :--- | :--- | :--- | :--- |
| F1 | [Red de voz](fases/1-red-de-voz/plan-tdd.md) | C1 a C4 | AC-1 a AC-4 | - | PEN |
| FV | [Verificación final](03-verificacion-final.md) | - | todos | - | PEN |

## Decisiones cerradas (no reabrir)

1. **D-1**: tras los reintentos, una pista con voz se reemplaza por la suma de los stems sin voz de `htdemucs` (batería, bajo y otros) y se vuelve a medir (agente, 2026-12-01).
2. **D-2**: `tracks.json` marca `vocals_removed` y la comparación muestra el aviso `warning.music_vocals_removed`.
3. **D-3**: la receta de HeartMuLa suma demucs 4.1.0 con las mismas dependencias que ACE-Step, y `evaluates=True`.
4. **D-4**: la orquestación (medir, regenerar, quitar la voz y volver a medir) es una función con las tres acciones inyectadas, `evaluation.guard`, para probarla sin GPU.

## Reglas críticas

- La música es siempre instrumental: ninguna pista con voz sale como buena.
- torch, demucs y soundfile se importan dentro de funciones (`codigo-python.md`).
- Lo que carga un modelo, con el turno de la GPU (`turno-gpu.md`).
- Textos visibles en los tres catálogos.

## Matriz de verificación

| AC | Fase | Ciclo | Test | Verificación real |
| :--- | :--- | :--- | :--- | :--- |
| AC-1 | F1 | C1 | `server/tests/unit/src/content_studio/music/test_evaluation.py::test_ac1_*` | HeartMuLa 30 s (03 §2) |
| AC-2 | F1 | C1 | `test_evaluation.py::test_ac2_*` | ídem |
| AC-3 | F1 | C2 | `server/tests/unit/src/content_studio/music/test_manifest.py::test_ac3_*` y `client/tests/unit/src/features/music/MusicCompare.test.tsx` | ídem |
| AC-4 | F1 | C3 | `server/tests/unit/src/content_studio/music/engines/test_registry.py::test_ac4_*` | `studio music --model heartmula --evaluate` |

## WARNING y PENDING

- WARNING: se actualiza [heartmula-canta](../../process/WARNING/heartmula-canta.md) con la red de voz. Instalar demucs en el venv de HeartMuLa es un paso del usuario (`studio engines repair heartmula`).
- PENDING: ninguna prevista.
