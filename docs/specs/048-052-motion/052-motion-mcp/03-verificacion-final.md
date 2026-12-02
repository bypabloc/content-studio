# Spec 052: verificación final

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `052-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-052/` o `tmp/spec-052/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

Una sola vez, con todos los commits de las fases hechos y antes del push (plan-format.md §4). Si algo falla, se corrige con commits `fix: …` y se repite solo lo rojo.

## 1. Batería

| # | Comando | Aplica si |
| :--- | :--- | :--- |
| 1 | `uv run ruff check && uv run ruff format --check` | siempre |
| 2 | `python -m devtools test-runner --type=all` | siempre |
| 3 | `uv run pytest -m local` | el lote tocó un motor |
| 4 | `python -m devtools agent-context` y `python -m devtools rules` | el lote tocó `.agents/` y `.claude/` |
| 5 | `python -m devtools test-runner --type=e2e` y `python -m devtools app-check run --scenario=051-motion` | el lote tocó el client |
| 6 | Cadena integral por MCP (03 §2) | siempre |

## 2. Comprobaciones propias

Verificación integral del lote, con todas las salidas juntas en el reporte:

1. `uv run studio mcp config --client claude-code` y un cliente MCP de prueba por stdio (el que usan los tests de la spec 029) [AC-1].
2. Cadena de AC-3, con un guion de ~30 s sobre content-studio y una voz aprobada; anotar los ids de los cuatro trabajos [AC-2, AC-3].
3. Mediciones del MP4 como en 050 §2 de su verificación (duración, `ebur128`, espectrograma y hoja de contacto con `image-reader`) [AC-3].
4. `uv run studio motion analyze <MP4 integral>` y `uv run studio motion compare` contra el análisis del catálogo de 048: ΔE < 5 en el fondo (el tema se respeta) [049, AC-7].
5. Tabla final en el PR con las salidas del lote: catálogo 9:16 y 4:5 (048), análisis (049), video narrado (050), capturas de la sección (051) y el MP4 integral (052).

## 3. Escucha

Las rutas de todas las salidas del lote van en el reporte y en el PR; el usuario mira y escucha. Nada espera esa revisión.

## 4. Cierre, PR y merge

- [ ] Toda decisión con su ficha en `WARNING/` y todo pendiente en `PENDING/`: lo que quede solo en esta carpeta se pierde.
- [ ] Ficha funcional de `docs/process/01-done/motion.md` actualizada («Qué hace hoy», «Dónde vive», Historial, `actualizada`).
- [ ] Spec de lote: deja sus fases en `IMP` en su README.
- [ ] Última spec del lote: `git rm -r docs/specs/048-052-motion/`, quitar las cinco filas de `docs/specs/README.md` y sacar de `docs/process/02-next/` lo que el lote cerró, en el último commit.
- [ ] `git fetch origin dev` y merge de `origin/dev` si avanzó; un solo push.
- [ ] `gh pr list --head feature/052-motion-mcp`; si no existe, `gh pr create --base dev` con problema, solución, cómo probar (comandos reales), rutas de `out/` y fichas WARNING/PENDING.
- [ ] `gh pr checks <n> --watch`; con todo verde, `gh pr merge <n> --merge`.
- [ ] Desde el principal: `git fetch origin dev` y `python -m devtools worktree close 052-motion-mcp`.
