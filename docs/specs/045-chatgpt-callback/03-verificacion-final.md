# Spec 045: verificación final

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../process/WARNING/README.md) (ficha `045-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-045/` o `tmp/spec-045/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Batería

| # | Comando | Aplica si |
| :--- | :--- | :--- |
| 1 | `uv run ruff check && uv run ruff format --check` | siempre |
| 2 | `python -m devtools test-runner --type=all --git-mode=unmerged` | siempre |
| 3 | `python -m devtools test-runner --type=e2e` | toca el client |

## 2. Comprobaciones propias

1. Las páginas de éxito y de error en claro y oscuro (`tmp/spec-045/`), revisadas con `image-reader` [AC-1, AC-2].
2. Con la sesión real, `GET /llm/chatgpt/status` y la tarjeta sin «· plan» [AC-3].

## 3. Cierre, PR y merge

- [ ] `PENDING/suscripciones-siwc-login.md` cerrada con su fila; `WARNING/044-sign-in-chatgpt-experimental.md` con el resultado del login real; `01-done/llm.md`.
- [ ] `git rm -r docs/specs/045-chatgpt-callback/` y su fila del índice.
- [ ] Un push, PR a `dev`, checks, merge y `worktree close 045-chatgpt-callback`.
