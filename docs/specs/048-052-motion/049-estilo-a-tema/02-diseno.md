# Spec 049: diseño

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `049-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-049/` o `tmp/spec-049/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Flujo

```mermaid
flowchart TD
    R["ref.mp4 del usuario"] --> A["studio motion analyze (trabajo motion.analyze, CPU)"]
    A --> P["palette.json [AC-1]"]
    A --> C["cuts.json [AC-2]"]
    A --> E["audio-events.json [AC-3]"]
    A --> S["contact-*.png, strip-*.png [AC-4]"]
    P & C & E --> F["ficha.md a medio llenar [AC-5]"]
    R --> K["studio motion pick [AC-6]"]
    F --> G["skill estilo-a-tema: image-reader mira hojas y tiras, el agente completa la ficha y escribe el tema"]
    G --> T["server/motion/src/themes/<tema>/ + catálogo"]
    T --> O["render propio → analyze → studio motion compare [AC-7]"]
```

## 2. CLI

| Superficie | Entrada | Salida | Errores |
| :--- | :--- | :--- | :--- |
| `uv run studio motion analyze VIDEO [--scene-threshold 0.3]` | un video local | `out/motion/<AAAA-MM-DD>-<id>-<nombre>/` con los archivos de AC-5 | exit 2 `input_not_found` (código que ya existe si lo hay) |
| `uv run studio motion pick VIDEO --at S --xy X,Y [--xy X,Y …]` | segundo y puntos en píxeles del video | JSON por línea | exit 2 `pick_out_of_frame` |
| `uv run studio motion compare REF_DIR OWN_DIR` | dos carpetas de `analyze` | un JSON | exit 2 `analysis_not_found` |

## 3. Datos

`palette.json`: `{"colors": [{"hex": "#0E0E10", "share": 0.61}, …], "frames": 47, "size": [96, 170]}`.
`cuts.json`: `{"fps": 30, "threshold": 0.3, "cuts": [{"t": 5.0, "frame": 150}], "scenes": [{"start": 0, "end": 5.0, "frames": 150}]}`.
`audio-events.json`: `{"events": [{"t": 1.23, "dur": 0.03, "centroid": 5200, "flatness": 0.2, "peak_db": -12.1, "class": "click"}], "per_minute": 31.5, "bed_db": -32.0}`.

## 4. Diseño por módulo

### 4.1 `palette.py`

`sample(video, fps=1, size=(96, 170)) -> list[tuple[int, int, int]]` (ffmpeg a `rawvideo rgb24` por `pipe:1`); `kmeans(pixels, k=8, seed=0, iters=12)` con inicialización k-means++ con `random.Random(seed)`; colores con menos de 0,5 % se descartan.

### 4.2 `cuts.py`

`command(video, threshold)` → `ffmpeg -i V -vf "select='gt(scene,T)',showinfo" -f null -`; `parse(stderr, fps)` lee `pts_time:`; `scenes(cuts, duration, fps)`.

### 4.3 `audio_events.py`

`command(video)` → `ffmpeg -i V -af "asetnsamples=n=480,astats=metadata=1:reset=1,aspectralstats=measure=centroid+flatness,ametadata=print:file=-" -f null -` (ventanas de 10 ms a 48 kHz). `windows(texto)` → lista de `(t, rms_db, centroid, flatness)`. `detect(ventanas)`: el fondo es la mediana del RMS; un evento empieza cuando el RMS supera el fondo en 9 dB y termina cuando baja a menos de 3 dB sobre él. Clases (de la guía):

| Clase | Regla |
| :--- | :--- |
| `riser` | dura más de 0,3 s y su RMS sube de forma sostenida |
| `whoosh` | dura más de 0,18 s y la planitud media es mayor que 0,08 |
| `click` | dura menos de 0,09 s y el centroide es mayor que 2500 Hz |
| `pop` / `tonal` | el resto: `pop` si dura menos de 0,2 s; si no, `tonal` |

### 4.4 `sheets.py`

Hojas: `-ss <15·n> -t 15 -i V -vf "fps=2,scale=270:-1,tile=6x5" -frames:v 1 contact-<n>.png`. Tiras: `-ss <corte − 6/fps> -i V -vf "scale=360:-1,tile=6x2" -frames:v 1 strip-<n>.png` (12 cuadros seguidos a la tasa original).

### 4.5 `pick.py`, `compare.py`, `analyze_main.py`

- `pick(video, t, points)`: un cuadro con `-ss t -frames:v 1 -vf crop=1:1:X:Y -f rawvideo -pix_fmt rgb24 pipe:1` por punto; valida contra ancho y alto de ffprobe.
- `compare(ref, own)`: `hex → Lab` (sRGB D65), ΔE CIE76, mediana de `scenes[].frames`.
- `analyze_main.main(argv)`: corre lo anterior, escribe los JSON y `ficha.md` con la plantilla de la guía (§3.5): Resumen vacío, Paleta llena (rol «por asignar»), Tipografía, Layout, Items, Animaciones y Transiciones con una línea «medir en strip-<n>.png», Escenas llena, Diseño sonoro con el conteo por clase, y «Lo que no se copia» con la lista de la regla crítica.
- `services/motion_analyze.py`: `RESOURCE = 'cpu'`, `validate` (el archivo existe), `build_command`.

### 4.6 Skill `estilo-a-tema`

`.agents/skills/estilo-a-tema/SKILL.md` (y su espejo): cuándo se usa («imitar este estilo», «haz un tema como este video»), y los pasos:

1. Qué se copia y qué no (regla crítica del README).
2. `uv run studio motion analyze` por cada referencia.
3. `image-reader` abre hojas y tiras y responde preguntas concretas (fondo, tipografía y su ancho relativo, posiciones, qué entra en cada corte y en cuántos cuadros).
4. `motion pick` para los colores exactos (fondo en las esquinas, acento, texto).
5. Completar `ficha.md`; agrupar varias fichas en una familia si comparten sistema.
6. Escribir el tema en `server/motion/src/themes/<tema>/` (estructura de violet-night, cada número con su medición) y su composición de catálogo; regenerar `catalog.json`.
7. Render del catálogo, `analyze` de la réplica y `motion compare`: ΔE < 5 en los tres colores principales y duración de escena ±10 %; si no, corregir tokens y repetir.
8. Entregar las rutas de `out/motion/` al usuario: el parecido lo decide él.

## 5. Textos

| Clave en `messages/{es,en,pt}.json` | Texto en es |
| :--- | :--- |
| `error.pick_out_of_frame` | El punto {x},{y} está fuera del cuadro ({width}×{height}). |
| `error.analysis_not_found` | La carpeta {path} no tiene un análisis de motion. |
