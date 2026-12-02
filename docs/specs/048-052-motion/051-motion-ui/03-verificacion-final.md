# Spec 051: verificación final

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `051-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-051/` o `tmp/spec-051/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

Una sola vez, con todos los commits de las fases hechos y antes del push (plan-format.md §4). Si algo falla, se corrige con commits `fix: …` y se repite solo lo rojo.

## 1. Batería

| # | Comando | Aplica si |
| :--- | :--- | :--- |
| 1 | `uv run ruff check && uv run ruff format --check` | siempre |
| 2 | `python -m devtools test-runner --type=all` | siempre |
| 3 | `bun run --cwd client test`, `typecheck` y `lint` | toca el client |
| 4 | `python -m devtools test-runner --type=e2e` | toca el client |
| 5 | `python -m devtools app-check run --scenario=051-motion` y `--scenario=smoke`; capturas revisadas por `image-reader` | toca la UI |

## 2. Comprobaciones propias

1. Con el motor instalado: dos `motion.still` seguidos desde la app (o `POST /jobs`); el segundo tarda menos porque reutiliza el bundle (anotar ambos tiempos en el PR) [AC-1, AC-2].
2. `curl` con el token a `GET /motion/compositions` → las dos composiciones de 048 y 050 [AC-3].
3. `app-check --scenario=051-motion --data=real`: la sección muestra las salidas reales de narración y música en `MediaInputs` (solo para mirar: no escribe nada) [AC-8].
4. `image-reader` revisa `shots/motion-light.png` y `shots/motion-dark.png`: «¿textos cortados, controles superpuestos o contraste bajo?» [AC-8].

## 3. Escucha

No aplica: la sección no cambia el audio de los trabajos.

## 4. Cierre, PR y merge

- [ ] Toda decisión con su ficha en `WARNING/` y todo pendiente en `PENDING/`: lo que quede solo en esta carpeta se pierde.
- [ ] Ficha funcional de `docs/process/01-done/motion.md` actualizada («Qué hace hoy», «Dónde vive», Historial, `actualizada`).
- [ ] Spec de lote: deja sus fases en `IMP` en su README.
- [ ] `git fetch origin dev` y merge de `origin/dev` si avanzó; un solo push.
- [ ] `gh pr list --head feature/051-motion-ui`; si no existe, `gh pr create --base dev` con problema, solución, cómo probar (comandos reales), rutas de `out/` y fichas WARNING/PENDING.
- [ ] `gh pr checks <n> --watch`; con todo verde, `gh pr merge <n> --merge`.
- [ ] Desde el principal: `git fetch origin dev` y `python -m devtools worktree close 051-motion-ui`.
