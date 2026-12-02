# Spec 052: herramientas MCP de motion y verificación integral del lote

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `052-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-052/` o `tmp/spec-052/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

| Campo | Valor |
| :--- | :--- |
| Tipo | feature |
| Escala | Small (3–5 archivos) |
| Rama | `feature/052-motion-mcp` desde `origin/dev`, en `../content-studio-worktrees/052-motion-mcp/` |
| Depende de | `048-motion-base`, `049-estilo-a-tema`, `050-motion-audio` y `051-motion-ui` (comprobadas en la Precondición de 01) |
| Origen | Pedido del usuario |

## Objetivo

Que un asistente con MCP (Claude Code, Codex u otro) liste las composiciones y renderice un video de motion con la narración, las palabras y la música que ya pidió por MCP; y cerrar el lote 048–052 con una corrida integral de punta a punta.

## Cuándo leer cada archivo

| Archivo | Qué trae | Cuándo leer |
| :--- | :--- | :--- |
| [01-contexto-y-decision.md](01-contexto-y-decision.md) | Precondición, hallazgos, decisiones, AC | Primero |
| [fases/1-herramientas/](fases/1-herramientas/plan-tdd.md) | Catálogo MCP y armado de params | Al implementar la fase 1 |
| [03-verificacion-final.md](03-verificacion-final.md) | Verificación integral del lote, cierre y borrado de la carpeta del lote | Con todos los commits hechos |

## Estado por fase

| Fase | Qué | Ciclos | AC | Commit | Estado |
| :--- | :--- | :--- | :--- | :--- | :--- |
| F1 | [Herramientas](fases/1-herramientas/plan-tdd.md) | C1, C2 | AC-1, AC-2 | - | PEN |
| FV | [Verificación integral](03-verificacion-final.md) | - | todos (AC-3 aquí) | - | PEN |

## Decisiones cerradas (no reabrir)

1. **D-1**: dos herramientas, `studio_motion_compositions` (solo lectura) y `studio_render_motion`; el análisis de referencias (049) no se publica por MCP.
2. **D-2**: `studio_render_motion` encola y devuelve el trabajo al instante, como `studio_narrate`; se espera con `studio_wait_job`.
3. **D-3**: la verificación integral corre la cadena completa por MCP, no por la UI.

## Reglas críticas

- Solo lo que piden los AC; nada de «Fuera de alcance».
- Las descripciones de las herramientas van en inglés (las lee el modelo); la lista del test de AC-1 es cerrada.
- Lo que carga un modelo va con el turno de la GPU (`studio` y el worker lo toman solos).
- El último commit borra `docs/specs/048-052-motion/` y sus filas del índice.

## Matriz de verificación

| AC | Fase | Ciclo | Test | Verificación real |
| :--- | :--- | :--- | :--- | :--- |
| AC-1 | F1 | C1 | `server/tests/unit/src/content_studio/mcp_server/test_catalog.py` (`EXPECTED` y `read_only`) | `studio mcp` lista las herramientas |
| AC-2 | F1 | C2 | `server/tests/unit/src/content_studio/mcp_server/test_tools.py::test_ac2_render_motion_params` | trabajo encolado por MCP |
| AC-3 | FV | - | solo la corrida real | cadena integral de 03 §2 |

## WARNING y PENDING

- WARNING: `052-motion-mcp.md` si el ejecutor toma decisiones.
- PENDING: lo que la verificación integral no pueda cerrar.
