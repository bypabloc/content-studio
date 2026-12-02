# Spec 049: contexto y decisión

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `049-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-049/` o `tmp/spec-049/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Precondición

```bash
git log origin/dev --merges --oneline | grep -q 'feature/048-motion-base' || echo FALLA
git cat-file -e origin/dev:server/motion/src/themes/violet-night/tokens.ts || echo FALLA
git cat-file -e origin/dev:server/src/content_studio/services/motion_render.py || echo FALLA
```

## 2. Contexto

Con la spec 048, content-studio renderiza el tema violet-night. Para sumar temas, la guía propone medir videos de referencia: paleta por k-means, colores exactos con un selector, cortes cuadro a cuadro, curvas de movimiento y un mapa de eventos de sonido, todo volcado a una ficha por video que después se agrupa en familias y se vuelve código. Hoy eso exige scripts sueltos; esta spec lo vuelve comandos de `studio` y una skill.

### Términos

| Término | Significado | En el código |
| :--- | :--- | :--- |
| Hoja de contacto | Mosaico de cuadros a 2 por segundo para ver el video de un vistazo | `contact-<n>.png` |
| Tira | 12 cuadros seguidos alrededor de un corte, para medir duraciones y curvas | `strip-<n>.png` |
| Ficha | Markdown con las secciones de la guía (paleta, tipografía, layout, animaciones, escenas, sonido, lo que no se copia) | `ficha.md` |
| Evento de sonido | Tramo con energía sobre el fondo, con duración, centroide, planitud y clase | `audio-events.json` |

### Hallazgos de la exploración

- **La salida de un trabajo va a `out/<primera parte del kind>/`.** `server/src/content_studio/jobs/worker.py` (`job['kind'].split('.')[0]`): `motion.analyze` sale en `out/motion/`, junto a los renders.
- **ffmpeg ya es requisito y se llama desde `common/ffmpeg`.** `media/normalize.py` y `editor/render_video.py` lo usan con argumentos separados.
- **El server no tiene numpy** (`server/pyproject.toml`): k-means y clasificación van en Python puro sobre pocos datos (cuadros de 96×170 a 1 por segundo; ventanas de 10 ms).
- **La transcripción, la visión y la diarización tienen su venv**, pero ninguna mide color ni cortes: no se reutilizan.
- **La guía midió en su caso** clics de 15–50 ms con centroide de 4–7 kHz, whoosh de ~460 ms y ~550 Hz y una base a ~-32 dBFS: son los rangos de las clases (`docs/research/remotion-video/03-imitar-estilos.md` §3.4).

## 3. Solución

- `content_studio/motion/`: `palette.py`, `cuts.py`, `audio_events.py`, `sheets.py`, `pick.py`, `compare.py` y `analyze_main.py`.
- Servicio `motion.analyze` y subcomandos `motion analyze`, `motion pick` y `motion compare`.
- Skill `estilo-a-tema` en `.agents/skills/` y `.claude/skills/`.

- **D-1: ffmpeg y stdlib** — la medición es de pocos datos y ffmpeg ya calcula escenas y estadísticas espectrales. Se descarta el venv de visión (OpenCV y numpy) porque ataría el análisis a instalar un motor, y una dependencia nueva en el server.
- **D-2: trabajo para `analyze`, comando directo para `pick` y `compare`** — `analyze` tarda lo que dura el video; `pick` lee un píxel y `compare` lee dos JSON. Se descarta encolar los tres (la cola no aporta en lo instantáneo).
- **D-3: ficha a medio llenar** — lo medible se mide; tipografía y animaciones necesitan mirar las tiras, y eso lo hace el agente con `image-reader`. Se descarta OCR o detección de fuentes (otra dependencia, resultados dudosos).
- **D-4: ΔE CIE76** — basta para «parecido o no» con el umbral 5. Se descarta CIEDE2000 (más código sin cambiar la decisión).
- **D-5: `image-reader`** — lo exige `image_read_guard.py`.
- **D-6: estructura de violet-night** — un tema nuevo copia la estructura de carpetas de 048 y se registra en `Root.tsx` y `catalog.json`.

## 4. Fuera de alcance

- Medir curvas automáticamente (ajuste de easing desde las tiras): lo hace el agente con la tabla de la guía.
- Detectar fuentes por OCR.
- Convertir las otras siete familias de la guía: [02-next/11-motion-mas-temas](../../../process/02-next/11-motion-mas-temas.md).
- Descargar videos de referencia: el usuario trae sus archivos.

## 5. Criterios de aceptación

- **AC-1**: WHEN `palette.kmeans(pixels, k=8, seed=0)` recibe píxeles de 3 colores puros en proporción 60/30/10 THEN devuelve esos 3 colores en hex ordenados por participación, con `share` ±0,01, y el mismo resultado en dos corridas.
- **AC-2**: WHEN `cuts.parse(salida de showinfo)` recibe una salida grabada de `select='gt(scene,T)',showinfo` THEN devuelve los tiempos de corte en segundos y en cuadros, y las escenas con inicio, fin y duración.
- **AC-3**: WHEN `audio_events.detect(ventanas)` recibe ventanas de 10 ms con RMS, centroide y planitud sintéticos THEN detecta cada evento con inicio y duración ±10 ms y lo clasifica como `click`, `pop`, `whoosh`, `riser` o `tonal` con las reglas de 02 §4.3.
- **AC-4**: WHEN `sheets.contact_commands(video, duración)` y `sheets.strip_commands(video, cortes, fps)` corren THEN arman los comandos de ffmpeg de 02 §4.4 (una hoja cada 15 s; una tira de 12 cuadros que empieza 6 cuadros antes de cada corte).
- **AC-5**: WHEN corre el trabajo `motion.analyze` sobre un video THEN su carpeta en `out/motion/` tiene `contact-*.png`, `strip-*.png`, `palette.json`, `cuts.json`, `audio-events.json` y `ficha.md` con la paleta, las escenas y el resumen de sonido llenos; un video sin audio deja `audio-events.json` con una lista vacía y la ficha lo dice.
- **AC-6**: WHEN `uv run studio motion pick ref.mp4 --at 2.5 --xy 10,20 --xy 540,960` THEN imprime una línea JSON por punto con `t`, `x`, `y` y `hex`; un punto fuera del cuadro sale con exit 2 y `pick_out_of_frame`.
- **AC-7**: WHEN `uv run studio motion compare <ref> <propia>` recibe dos carpetas de `analyze` THEN imprime un JSON con, por cada color de la referencia, el más cercano de la propia y su ΔE, y la duración mediana de escena de cada una con su cociente.
- **AC-8**: WHEN se corren `python -m devtools rules` y `agent-context` THEN la skill `estilo-a-tema` está sincronizada y ningún agente pasa su límite.
- **AC-9**: Given el MP4 9:16 de `violet-night-catalog` de la spec 048 When se analiza THEN la paleta tiene un color a ΔE < 5 de `#0E0E10` y otro de `#8985CB` o `#E6E5EA`, los cortes caen en 5, 10, 15, 20 y 25 s ±1 cuadro, y los eventos de sonido son los `Sfx` del catálogo ±15 %.

## 6. Debe sonar / no debe sonar

No aplica: la spec mide audio y no genera audio.
