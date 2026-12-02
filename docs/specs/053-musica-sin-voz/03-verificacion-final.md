# Spec 053: verificación final

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../process/WARNING/README.md) (ficha `053-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-053/` o `tmp/spec-053/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Batería

| # | Comando |
| :--- | :--- |
| 1 | `uv run ruff check && uv run ruff format --check` |
| 2 | `python -m devtools test-runner --type=all` |
| 3 | demucs en el venv de HeartMuLa (el paso de la receta) y `uv run pytest -m local` |
| 4 | `uv run studio music --model heartmula --style lofi-chill --duration 30 --evaluate` (toma el candado solo) |
| 5 | Duración, LUFS y pico, espectrograma revisado por `image-reader` y voz medida por demucs |

## 2. Comprobaciones propias

1. La corrida de HeartMuLa sale con `vocals_removed` (o limpia), y la voz medida queda bajo -25 dB [AC-1].
2. `tracks.json` con `vocals_removed` [AC-3].

## 3. Escucha

La ruta de la pista va en el PR.

## 4. Cierre, PR y merge

- [ ] Ficha `docs/process/01-done/music.md` actualizada.
- [ ] WARNING `heartmula-canta.md` actualizada.
- [ ] `git rm -r docs/specs/053-musica-sin-voz/` y su fila del índice.
- [ ] Un push, PR a `dev`, checks, merge y `worktree close`.
