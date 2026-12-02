# Spec 055: verificación final

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `NN-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-NN/` o `tmp/spec-NN/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Batería

| # | Comando | Aplica si |
| :--- | :--- | :--- |
| 1 | `uv run ruff check && uv run ruff format --check` | siempre |
| 2 | `python -m devtools test-runner --type=all` | siempre |
| 7 | `uv run studio llm script-audit --help`, un caso real y uno de error | toca el CLI |
| 8 | `python -m devtools test-runner --type=e2e` | toca el client |

## 2. Comprobaciones propias

1. `uv run studio llm script-audit --provider claude --text "<guion de 3 párrafos>"` → nota, resumen y hallazgos con índices válidos [AC-1].
2. `uv run studio llm diagnose <id de un trabajo fallido>` → causa y pasos [AC-2].
3. `python -m devtools app-check run --scenario=055-asistente` → capturas del informe y del diálogo [AC-4, AC-5].

## 4. Cierre, PR y merge

- [ ] WARNING `055-asistente-auditar-diagnosticar.md`.
- [ ] `docs/process/01-done/llm.md` con las dos tareas.
- [ ] Spec de lote: fases en `IMP`.
- [ ] Push, PR a `dev`, checks, merge y `worktree close`.
