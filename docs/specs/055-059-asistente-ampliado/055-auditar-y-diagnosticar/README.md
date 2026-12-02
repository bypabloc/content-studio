# Spec 055: auditar el guion y diagnosticar trabajos fallidos

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `NN-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-NN/` o `tmp/spec-NN/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

| Campo | Valor |
| :--- | :--- |
| Tipo | feature |
| Escala | Medium (6–10 archivos) |
| Rama | `feature/055-auditar-y-diagnosticar` desde `origin/dev`, en `../content-studio-worktrees/055-auditar-y-diagnosticar/` |
| Depende de | ninguna |
| Origen | Pedido del usuario (lote 055–059) |

## Objetivo

Dos tareas nuevas del asistente: «Auditar con IA» da un informe del guion (gancho, claridad, ritmo, afirmaciones dudosas, duración estimada) sin tocar el texto, y «Diagnosticar» explica por qué falló un trabajo de la cola y qué hacer.

## Cuándo leer cada archivo

| Archivo | Qué trae | Cuándo leer |
| :--- | :--- | :--- |
| [01-contexto-y-decision.md](01-contexto-y-decision.md) | Hallazgos, D-n, fuera de alcance, AC | Primero |
| [fases/1-server/](fases/1-server/plan-tdd.md) | Tareas, grupo `general` y CLI | Fase 1 |
| [fases/2-client/](fases/2-client/plan-tdd.md) | Botón de auditar, diagnóstico en la cola y selector del grupo | Fase 2 |
| [03-verificacion-final.md](03-verificacion-final.md) | Batería y corrida real | Al final |

## Estado por fase

| Fase | Qué | Ciclos | AC | Commit | Estado |
| :--- | :--- | :--- | :--- | :--- | :--- |
| F1 | [server](fases/1-server/plan-tdd.md) | C1–C4 | AC-1, AC-2, AC-3, AC-6 | bf6b327b | IMP |
| F2 | [client](fases/2-client/plan-tdd.md) | C5–C6 | AC-4, AC-5 | 05506d78 | IMP |
| FV | [Verificación final](03-verificacion-final.md) | - | todos | cierre | IMP |

## Decisiones cerradas (no reabrir)

1. **D-1**: `script_audit` es una tarea nueva del grupo `script`; la duración la calcula el código (`script_lint.estimate_seconds`), no el modelo (agente, 2026-12-02).
2. **D-2**: `job_diagnose` lee el error del trabajo y las últimas 200 líneas de su log (máx. 8000 caracteres) en `prepare` (agente).
3. **D-3**: grupo nuevo `general` (`llm.provider.general`) para lo que no es de una sección: diagnóstico, etiquetas y chat (agente).
4. **D-4**: el diagnóstico se abre desde la fila del trabajo con error, en un `UIDialog` (agente).
5. **D-5**: CLI `studio llm script-audit` y `studio llm diagnose`, como las tareas existentes (agente).

## Reglas críticas

- El LLM solo informa: auditar no cambia el guion y diagnosticar no reintenta nada.
- Cada `.py` de fuente en 300 líneas o menos; tests en 800.
- Textos visibles en los tres catálogos; prompts en español en `llm/prompts/`.

## Matriz de verificación

| AC | Fase | Ciclo | Test | Verificación real |
| :--- | :--- | :--- | :--- | :--- |
| AC-1 | F1 | C1 | `server/tests/unit/src/content_studio/llm/tasks/test_script_audit.py::test_ac1_*` | `studio llm script-audit` con un proveedor real |
| AC-2 | F1 | C2 | `server/tests/unit/src/content_studio/llm/tasks/test_job_diagnose.py::test_ac2_*` | `studio llm diagnose` sobre un trabajo fallido real |
| AC-3 | F1 | C3 | `server/tests/unit/src/content_studio/llm/providers/test_registry.py::test_ac3_*` | solo pytest |
| AC-4 | F2 | C5 | `tests/e2e/narration/happy-script-audit.e2e.ts` | app-check en la spec 059 |
| AC-5 | F2 | C6 | `tests/e2e/queue/happy-job-diagnose.e2e.ts` | app-check en la spec 059 |
| AC-6 | F1 | C4 | `server/tests/unit/src/content_studio/cli/test_llm.py::test_ac6_*` | `--help` y un caso real |

## WARNING y PENDING

- WARNING: `055-asistente-auditar-diagnosticar.md` (las decisiones D-1 a D-5).
- PENDING: ninguna.
