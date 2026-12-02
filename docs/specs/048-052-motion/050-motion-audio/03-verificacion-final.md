# Spec 050: verificación final

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `050-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-050/` o `tmp/spec-050/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

Una sola vez, con todos los commits de las fases hechos y antes del push (plan-format.md §4). Si algo falla, se corrige con commits `fix: …` y se repite solo lo rojo.

## 1. Batería

| # | Comando | Aplica si |
| :--- | :--- | :--- |
| 1 | `uv run ruff check && uv run ruff format --check` | siempre |
| 2 | `python -m devtools test-runner --type=all` | siempre |
| 3 | `uv run pytest -m local` | la composición cambia el catálogo |
| 4 | `uv run studio motion render --help | cat`, un caso real y uno de error (sin `--words`); sin TTY no pregunta nada | toca el CLI |
| 5 | narración, música y transcripción reales con `studio` (toman el candado solos) | genera audio |
| 6 | Duración, LUFS, pico y espectrograma en `tmp/spec-050/` revisado por `image-reader` | hay salidas de audio |

## 2. Comprobaciones propias

1. `uv run studio narration tts --model qwen-0.6b --style expert --voice <una voz aprobada> --text "<guion de ~30 s sobre content-studio>"` → `out/narration/…`.
2. `uv run studio music --model acestep --style lofi-chill --duration 40` → `out/music/…`.
3. Transcripción de la narración con el trabajo `transcribe` → `words.json`.
4. `tmp/spec-050/props.json` con `kicker`, `title`, `keywords`, `signature` («content-studio») y 4 beats (`Headline`, `Counter`, `NoteCard`, `Stamp`) por texto.
5. `uv run studio motion render --composition violet-night-narrated --format 9x16 --narration <wav> --words <json> --music <wav> --props tmp/spec-050/props.json` [AC-3, AC-4].
6. Mediciones [AC-6]:
   - `ffprobe -v error -show_entries format=duration -of csv=p=0 <mp4>` → narración + 1,5 s ±0,1.
   - `ffmpeg -i <mp4> -af ebur128=peak=true -f null - 2>&1 | tail -12` → -14 ±1 LUFS, pico ≤ -1 dBTP.
   - `ffmpeg -y -i <mp4> -lavfi showspectrumpic=s=800x300 tmp/spec-050/spec.png` → `image-reader`: «¿cortes, silencios inesperados o saturación?».
   - Hoja de contacto a 1 fps en `tmp/spec-050/contact.png` → `image-reader`: «¿hay subtítulos abajo en cada cuadro con voz? ¿aparecen titular, contador, tarjeta y sello?».
   - `ffmpeg -ss <at del 2.º beat / 30> -i <mp4> -frames:v 1 tmp/spec-050/beat2.png` → `image-reader` confirma el contador en pantalla [AC-2].

## 3. Escucha

Las rutas del MP4 y de la narración y la música usadas van en el reporte y en el PR: el usuario escucha el balance voz/música. Si hay que elegir el volumen de la música, el agente usa el «debe sonar» de 01, lo registra en `WARNING/050-motion-audio.md` y sigue.

## 4. Cierre, PR y merge

- [ ] Toda decisión con su ficha en `WARNING/` y todo pendiente en `PENDING/`: lo que quede solo en esta carpeta se pierde.
- [ ] Ficha funcional de `docs/process/01-done/motion.md` actualizada («Qué hace hoy», «Dónde vive», Historial, `actualizada`).
- [ ] Spec de lote: deja sus fases en `IMP` en su README.
- [ ] `git fetch origin dev` y merge de `origin/dev` si avanzó; un solo push.
- [ ] `gh pr list --head feature/050-motion-audio`; si no existe, `gh pr create --base dev` con problema, solución, cómo probar (comandos reales), rutas de `out/` y fichas WARNING/PENDING.
- [ ] `gh pr checks <n> --watch`; con todo verde, `gh pr merge <n> --merge`.
- [ ] Desde el principal: `git fetch origin dev` y `python -m devtools worktree close 050-motion-audio`.
