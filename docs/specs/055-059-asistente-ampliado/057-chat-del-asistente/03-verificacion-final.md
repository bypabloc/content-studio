# Spec 057: verificación final

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `NN-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-NN/` o `tmp/spec-NN/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Batería

`uv run ruff check && uv run ruff format --check`, `python -m devtools test-runner --type=all`, `python -m devtools test-runner --type=e2e`.

## 2. Comprobaciones propias

1. `uv run studio llm chat --provider claude --text "¿Qué estilo de música va con un tutorial tranquilo?"` → respuesta [AC-5].
2. Un turno que pida «narra 'Hola' con la voz por defecto» → acción `studio_narrate` válida [AC-3].
3. `python -m devtools app-check run --scenario=057-chat` [AC-6, AC-7].

## 4. Cierre, PR y merge

- [ ] WARNING `057-chat-del-asistente.md`; `01-done/llm.md`; fases en `IMP`.
- [ ] Push, PR a `dev`, checks, merge y `worktree close`.
