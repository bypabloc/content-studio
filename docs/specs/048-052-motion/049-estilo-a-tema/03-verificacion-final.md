# Spec 049: verificación final

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `049-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-049/` o `tmp/spec-049/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

Una sola vez, con todos los commits de las fases hechos y antes del push (plan-format.md §4). Si algo falla, se corrige con commits `fix: …` y se repite solo lo rojo.

## 1. Batería

| # | Comando | Aplica si |
| :--- | :--- | :--- |
| 1 | `uv run ruff check && uv run ruff format --check` | siempre |
| 2 | `python -m devtools test-runner --type=all` | siempre |
| 3 | `python -m devtools agent-context` y `python -m devtools rules`, más la validación headless (`agent-config-testing.md`) | toca `.agents/` y `.claude/` |
| 4 | `uv run studio motion analyze --help | cat`, un caso real y uno de error (un archivo que no existe); sin TTY no pregunta nada | toca el CLI |

## 2. Comprobaciones propias

Autoprueba con una salida de la spec 048 (no hace falta ningún video de terceros):

1. Si no existe, `uv run studio motion render --composition violet-night-catalog --format 9x16`.
2. `uv run studio motion analyze out/motion/<…>-violet-night-catalog/violet-night-catalog-9x16.mp4` → carpeta nueva en `out/motion/` [AC-5].
3. `palette.json`: un color a ΔE < 5 de `#0E0E10` y otro de `#8985CB` o `#E6E5EA` (con `uv run studio motion compare` contra una carpeta con esos tokens, o leyendo el JSON) [AC-9].
4. `cuts.json`: cortes en 5, 10, 15, 20 y 25 s ±1 cuadro [AC-9]. Si el umbral 0,3 no los encuentra, se ajusta, se registra en `WARNING/049-estilo-a-tema.md` y se repite.
5. `audio-events.json`: el conteo está a ±15 % de los `Sfx` declarados en `VioletNightCatalog.tsx` [AC-9].
6. `uv run studio motion pick <mp4> --at 1 --xy 5,5` → `#0E0E10` o a ΔE < 3 [AC-6].
7. `image-reader` abre `contact-0.png` y `strip-0.png`: «¿la hoja muestra 30 cuadros del primer tramo? ¿la tira muestra 12 cuadros seguidos alrededor del primer corte?» [AC-4].

## 3. Escucha

No aplica: la spec no genera audio.

## 4. Cierre, PR y merge

- [ ] Toda decisión con su ficha en `WARNING/` y todo pendiente en `PENDING/`: lo que quede solo en esta carpeta se pierde.
- [ ] Ficha funcional de `docs/process/01-done/motion.md` actualizada («Qué hace hoy», «Dónde vive», Historial, `actualizada`).
- [ ] Spec de lote: deja sus fases en `IMP` en su README.
- [ ] `git fetch origin dev` y merge de `origin/dev` si avanzó; un solo push.
- [ ] `gh pr list --head feature/049-estilo-a-tema`; si no existe, `gh pr create --base dev` con problema, solución, cómo probar (comandos reales), rutas de `out/` y fichas WARNING/PENDING.
- [ ] `gh pr checks <n> --watch`; con todo verde, `gh pr merge <n> --merge`.
- [ ] Desde el principal: `git fetch origin dev` y `python -m devtools worktree close 049-estilo-a-tema`.
