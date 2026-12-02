# Spec 059-verificacion-integral: verificación integral del lote del asistente

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `NN-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-NN/` o `tmp/spec-NN/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

| Campo | Valor |
| :--- | :--- |
| Tipo | feature |
| Escala | Micro (docs y escenarios de app-check) |
| Rama | `test/059-verificacion-integral` desde `origin/dev`, en `../content-studio-worktrees/059-verificacion-integral/` |
| Depende de | 055–058 fusionadas en `origin/dev` |
| Origen | Pedido del usuario (lote 055–059) |

## Objetivo

Correr todas las tareas nuevas con los proveedores reales y la app real, dejar las salidas para el usuario y borrar la carpeta del lote.

## AC

- **AC-1**: WHEN se corre cada tarea nueva (`script_audit`, `job_diagnose`, `script_draft`, `motion_props`, `library_tags`, `chat`) con Claude, Codex y ChatGPT THEN todas terminan en `done` o el fallo queda explicado en `PENDING/`.
- **AC-2**: WHEN se corre `python -m devtools app-check run --scenario=059-asistente` THEN recorre auditar, escribir, diagnosticar, chat con acción, etiquetas, motion y cuota sin errores.
- **AC-3**: WHEN cierra el lote THEN `docs/specs/055-059-asistente-ampliado/` no existe y `docs/process/01-done/llm.md` describe todo.

## Ciclos, archivos y commit

- Escenario `tests/e2e/app-check/059-asistente.check.ts`.
- `docs/process/01-done/llm.md` (Historial con los tiempos medidos).
- `git rm -r docs/specs/055-059-asistente-ampliado` y la fila del índice.
- Commit: `test: verificación integral del lote del asistente`.

## Verificación

1. Las seis tareas con los tres proveedores (`POST /jobs` o `studio llm`), con tiempos.
2. `app-check` real; las capturas las revisa `image-reader`.
3. `python -m devtools test-runner --type=all` y `e2e`.

## Decisiones cerradas (no reabrir)

1. **D-1**: la verificación con el modelo local se hace con una sola tarea (`script_audit`) para no ocupar la GPU de más (agente, 2026-12-02).

## WARNING y PENDING

- WARNING: ninguna nueva. PENDING: lo que no pase con un proveedor real.
