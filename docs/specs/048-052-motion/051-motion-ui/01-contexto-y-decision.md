# Spec 051: contexto y decisión

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `051-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-051/` o `tmp/spec-051/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Precondición

```bash
git log origin/dev --merges --oneline | grep -q 'feature/048-motion-base' || echo FALLA
git log origin/dev --merges --oneline | grep -q 'feature/050-motion-audio' || echo FALLA
git cat-file -e origin/dev:server/motion/catalog.json || echo FALLA
```

## 2. Contexto

Con 048 y 050, motion se usa por CLI. La app tiene una sección por herramienta (`client/src/app/nav.ts`), una cola con avance por SSE y una sección Motores que instala recetas. Falta una sección para motion y una forma rápida de ver cómo queda antes de renderizar todo el video.

### Hallazgos de la exploración

- **Cada sección es una línea en `navItems()`** y una carpeta en `client/src/features/<área>/` (`client/src/app/nav.ts`).
- **`LicenseDialog` ya existe** en `client/src/features/narration/LicenseDialog.tsx` y lo usa `NarrationOptions.tsx`; Motores muestra la licencia como badge (`EngineCard.tsx`, `engine.commercial`).
- **La API rechaza instalar sin licencia con 409 `engine_license_required`** (`api/routes/engines.py`), y 048 sumó `accept_license` a la lista de motores.
- **Las salidas se sirven por la API** (`api/routes/files.py`, `media.py`): un PNG o MP4 de `out/motion/` se muestra igual que los audios.
- **Bundlear con webpack tarda varios segundos en cada render** (medido en la guía: ~10–20 s en un proyecto de un tema); para cuadros fijos es casi todo el tiempo.

## 3. Solución

- Server: caché del bundle, trabajo `motion.still` y `GET /motion/compositions`.
- Client: `features/motion/` con `MotionPage`, `PropsForm` (desde el esquema), `MediaInputs` y `StillPreview`; licencia de Remotion en `EngineCard`.

- **D-1: cuadros fijos en el server** — `renderStill` da la imagen real a la resolución final. Se descarta `@remotion/player` porque metería Remotion y los temas en el bundle del client (lo distribuiría el instalador, contra 048 D-1), y además no está verificado en WebView2.
- **D-2: caché por hash** — `bundle()` solo corre si cambian las fuentes o el lock. Se descarta un servidor de Remotion siempre vivo (otro proceso que cuidar).
- **D-3: formulario desde el esquema** — el catálogo ya tiene el esquema JSON (048, D-9). Se descarta un formulario escrito a mano por composición (no escala con temas nuevos) y una librería de formularios JSON Schema (dependencia nueva).
- **D-4: `LicenseDialog`** — reutilizar lo que hay. Se descarta un diálogo nuevo.
- **D-5: grupo «Generar»** — motion produce un archivo nuevo, como Narración y Música.

## 4. Fuera de alcance

- Vista previa en movimiento: [02-next/14-motion-player](../../../process/02-next/14-motion-player.md).
- Editar el video en la línea de tiempo del Editor o importarlo como capa: [02-next/13-motion-overlays-editor](../../../process/02-next/13-motion-overlays-editor.md).
- Encadenar narración, música y transcripción desde la sección (cada una tiene la suya; aquí se eligen sus salidas).

## 5. Criterios de aceptación

- **AC-1**: WHEN `bundle_cache.key(fuentes, lock)` se calcula dos veces sin cambios THEN da la misma clave; si cambia un archivo de `src/` o el lock THEN cambia; y `render.mjs` recibe `--bundle <carpeta>` cuando la carpeta de esa clave ya existe.
- **AC-2**: WHEN se encola `motion.still` con `composition`, `format`, `props`, `frames: [0, 150, 600]` y los medios de 050 THEN `validate` aplica las reglas de `motion.render` más `frames` dentro de la duración (`invalid_still_frames`), y el trabajo deja un PNG por cuadro y `result.json` con sus rutas.
- **AC-3**: WHEN el client pide `GET /motion/compositions` THEN recibe `{engine_ready, compositions: [{id, theme, formats, requires, duration_s, props}]}` desde `catalog.json`, también con el motor sin instalar.
- **AC-4**: WHEN `schemaFields(esquema)` recibe un esquema con `string`, `number` con mínimo y máximo, `boolean`, `enum`, `string[]` y un objeto anidado THEN da un campo de cada tipo y un campo JSON para el anidado, con los obligatorios marcados.
- **AC-5**: Given `MotionPage` When carga, cuando el motor falta, cuando hay error y cuando hay composiciones THEN muestra cargando, el aviso con el botón «Instalar Remotion» que lleva a Motores, el error con reintentar, o el formulario; «Vista previa» encola `motion.still` y muestra los PNG al terminar; «Renderizar» encola `motion.render` y el resultado muestra el video.
- **AC-6**: Given una receta con `accept_license` When se pulsa instalar en `EngineCard` THEN abre `LicenseDialog` con `license.remotion`, y solo al aceptar guarda el setting y pide la instalación.
- **AC-7**: WHEN corre `test-runner --type=e2e` THEN el camino feliz (elegir `violet-night-narrated`, llenar, vista previa, renderizar) y el negativo (motor sin instalar) pasan contra la API grabada.
- **AC-8**: WHEN corre `python -m devtools app-check run --scenario=051-motion` THEN la sección abre en claro y oscuro, el formulario se ve, y las capturas de `tmp/app-check/<run>/shots/` no muestran textos cortados (revisadas por `image-reader`).

## 6. Debe sonar / no debe sonar

No aplica: la sección encola los trabajos de 048 y 050 sin cambiar su audio.
