# Spec 056-crear-con-ia: crear con IA: guion desde un tema, props de motion y etiquetas

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `NN-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-NN/` o `tmp/spec-NN/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

| Campo | Valor |
| :--- | :--- |
| Tipo | feature |
| Escala | Medium (6–10 archivos) |
| Rama | `feature/056-crear-con-ia` desde `origin/dev`, en `../content-studio-worktrees/056-crear-con-ia/` |
| Depende de | 055 (grupo `general`; comprobado en 01 §1) |
| Origen | Pedido del usuario (lote 055–059) |

## Objetivo

Tres tareas que crean en vez de corregir: «Escribir con IA» arma un guion que cumple las reglas del formato desde un tema y una duración; «Llenar con IA» completa los textos de una composición de motion; «Sugerir etiquetas» propone etiquetas y un título para un ítem de la biblioteca.

## Cuándo leer cada archivo

| Archivo | Qué trae | Cuándo leer |
| :--- | :--- | :--- |
| [01-contexto-y-decision.md](01-contexto-y-decision.md) | Hallazgos, D-n, AC | Primero |
| [fases/1-server/](fases/1-server/plan-tdd.md) | Las tres tareas y el CLI | Fase 1 |
| [fases/2-client/](fases/2-client/plan-tdd.md) | Botones y diálogos | Fase 2 |
| [03-verificacion-final.md](03-verificacion-final.md) | Batería y corridas reales | Al final |

## Estado por fase

| Fase | Qué | Ciclos | AC | Commit | Estado |
| :--- | :--- | :--- | :--- | :--- | :--- |
| F1 | [server](fases/1-server/plan-tdd.md) | C1–C3 | AC-1, AC-2, AC-3 | 9b48d9fa | IMP |
| F2 | [client](fases/2-client/plan-tdd.md) | C4–C6 | AC-4, AC-5, AC-6 | bacb2474 | IMP |
| FV | [Verificación final](03-verificacion-final.md) | - | todos | cierre | IMP |

## Decisiones cerradas (no reabrir)

1. **D-1**: `script_draft` (grupo `script`) se valida con `script_lint`: sin cifras y con la duración estimada a ±35 % de la pedida; si no, reintenta (agente, 2026-12-02).
2. **D-2**: `motion_props` (grupo `script`) solo llena las props de tipo texto o lista de textos del esquema de la composición; las demás quedan como están (agente).
3. **D-3**: `library_tags` (grupo `general`) reusa la grafía de las etiquetas que ya existen y propone de 1 a 6 (agente).
4. **D-4**: el guion generado reemplaza el del editor solo tras «Usar este guion» (con confirmación si había texto) (agente).

## Reglas críticas

- El LLM propone; nada se guarda ni reemplaza sin la acción del usuario.
- Cada `.py` en 300 líneas o menos; textos en los tres catálogos.

## Matriz de verificación

| AC | Fase | Ciclo | Test | Verificación real |
| :--- | :--- | :--- | :--- | :--- |
| AC-1 | F1 | C1 | `server/tests/unit/src/content_studio/llm/tasks/test_script_draft.py::test_ac1_*` | `studio llm script-draft` real |
| AC-2 | F1 | C2 | `server/tests/unit/src/content_studio/llm/tasks/test_motion_props.py::test_ac2_*` | corrida real y `motion.still` |
| AC-3 | F1 | C3 | `server/tests/unit/src/content_studio/llm/tasks/test_library_tags.py::test_ac3_*` | corrida real |
| AC-4 | F2 | C4 | `tests/e2e/narration/happy-script-draft.e2e.ts` | app-check |
| AC-5 | F2 | C5 | `tests/e2e/motion/happy-motion-props.e2e.ts` | app-check |
| AC-6 | F2 | C6 | `tests/e2e/library/happy-library-tags.e2e.ts` | app-check |

## WARNING y PENDING

- WARNING: `056-crear-con-ia.md`.
- PENDING: ninguna.
