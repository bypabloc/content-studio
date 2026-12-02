# Spec 054: verificación final

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../process/WARNING/README.md) (ficha `054-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-054/` o `tmp/spec-054/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Batería

| # | Comando |
| :--- | :--- |
| 1 | `uv run ruff check && uv run ruff format --check` |
| 2 | `python -m devtools test-runner --type=all` |
| 3 | `python -m devtools test-runner --type=e2e` |
| 4 | La narración del «debe sonar» de `01`, con una base aislada (`--db tmp/spec-054/db.sqlite`) y el léxico en su ajuste |

## 2. Comprobaciones propias

1. `params.json` del trabajo con `lexicon` [AC-2]; `script.json` con `text` y `spoken` [AC-3]; `--evaluate` sin errores [AC-4].
2. Duración y LUFS de la salida.

## 3. Escucha

La ruta va en el PR.

## 4. Cierre, PR y merge

- [ ] Ficha `docs/process/01-done/narration.md` actualizada.
- [ ] `git rm -r docs/specs/054-lexico-pronunciacion/` y su fila del índice.
- [ ] Un push, PR a `dev`, checks, merge y `worktree close`.
