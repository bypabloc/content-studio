# Spec 048: verificación final

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `048-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-048/` o `tmp/spec-048/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

Una sola vez, con todos los commits de las fases hechos y antes del push (plan-format.md §4). Si algo falla, se corrige con commits `fix: …` y se repite solo lo rojo.

## 1. Batería

| # | Comando | Aplica si |
| :--- | :--- | :--- |
| 1 | `uv run ruff check && uv run ruff format --check` | siempre |
| 2 | `python -m devtools test-runner --type=all` | siempre |
| 3 | `uv run pytest -m local` (incluye `server/tests/integration/test_motion.py` y `test_venvs.py` con `remotion`) | toca un motor |
| 4 | `python -m devtools agent-context` y `python -m devtools rules`, más la validación headless (`agent-config-testing.md`) | toca `.agents/`, `.claude/` y `AGENTS.md` |
| 5 | `uv run studio motion --help | cat`, un caso real y uno de error (`--composition nope`); sin TTY no pregunta nada | toca el CLI |

## 2. Comprobaciones propias

1. `uv run studio engines install remotion | cat` → exit 2 con `engine_license_required` [AC-3]. Luego `uv run studio engines install remotion --accept-license` → motor instalado; `uv run studio engines verify remotion` pasa [AC-1, AC-2].
2. `uv run studio motion list` → una línea con `violet-night-catalog` y sus cuatro formatos [AC-5].
3. `uv run studio motion render --composition violet-night-catalog --format 9x16` y lo mismo con `--format 4x5` → dos carpetas en `out/motion/` [AC-9]. Con cada MP4:
   - `ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames -of json <mp4>` → h264, 1080×1920 (o 1080×1350), 30/1 y 900 cuadros ±1.
   - `ffmpeg -i <mp4> -af ebur128=peak=true -f null - 2>&1 | tail -12` → pico ≤ -1 dBTP e integrado mayor que -30 LUFS (§6 de 01).
   - Hoja de contacto: `ffmpeg -y -i <mp4> -vf "fps=1,scale=270:-1,tile=6x5" -frames:v 1 tmp/spec-048/contact-9x16.png`; la abre `image-reader` con este pedido: «¿se ven fondo con bruma violeta, titular con degradado, narración abajo, teléfono con chat, tarjetas, contador e íconos de línea? ¿algún texto cortado o fuera del cuadro?».
4. `uv run pytest -m local server/tests/integration/test_motion.py::test_ac9_still` → el cuadro 0 de cada formato sale con el tamaño esperado [AC-9].
5. `ffmpeg -i <motor>/sfx/violet-night/pop.wav -af astats -f null - 2>&1 | grep -i peak` → pico ≤ -1 dBFS, igual que en la prueba de AC-6.

## 3. Escucha

Las rutas de los dos MP4 de `out/motion/` van en el reporte y en el PR para que el usuario los vea y escuche; nada espera esa revisión.

## 4. Cierre, PR y merge

- [ ] Toda decisión con su ficha en `WARNING/` y todo pendiente en `PENDING/`: lo que quede solo en esta carpeta se pierde.
- [ ] Ficha funcional de `docs/process/01-done/motion.md` actualizada («Qué hace hoy», «Dónde vive», Historial, `actualizada`).
- [ ] Spec de lote: deja sus fases en `IMP` en su README.
- [ ] `git fetch origin dev` y merge de `origin/dev` si avanzó; un solo push.
- [ ] `gh pr list --head feature/048-motion-base`; si no existe, `gh pr create --base dev` con problema, solución, cómo probar (comandos reales), rutas de `out/` y fichas WARNING/PENDING.
- [ ] `gh pr checks <n> --watch`; con todo verde, `gh pr merge <n> --merge`.
- [ ] Desde el principal: `git fetch origin dev` y `python -m devtools worktree close 048-motion-base`.
