# Spec 051: diseño

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `051-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-051/` o `tmp/spec-051/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Flujo

```mermaid
flowchart TD
    A["#/motion"] --> B["GET /motion/compositions [AC-3]"]
    B -->|"engine_ready = false [AC-5]"| C["aviso + Instalar Remotion → Motores → LicenseDialog [AC-6]"]
    B -->|"composiciones"| D["composición + formato + PropsForm [AC-4] + MediaInputs"]
    D -->|"Vista previa"| E["POST /jobs motion.still [AC-2] → bundle en caché [AC-1] → PNG"]
    D -->|"Renderizar"| F["POST /jobs motion.render → video en el resultado"]
```

## 2. API

| Superficie | Entrada | Salida | Errores |
| :--- | :--- | :--- | :--- |
| `GET /motion/compositions` | ninguna | `{engine_ready: bool, compositions: [...]}` | ninguno |
| `POST /jobs` `kind: motion.still` | los de `motion.render` + `frames: int[]` (1 a 6) | el trabajo | `error.invalid_still_frames` y los de 048 y 050 |

## 3. Datos

Caché: `<motor>/motion/cache/bundle-<sha256[:16]>/`; `render.mjs` suma `--bundle <carpeta>` (usa esa salida de `bundle()`) y `--still <cuadros>` (llama a `renderStill` por cuadro). Solo se guarda la última clave: al crear una nueva se borra la anterior (la crea y la borra el motor, no datos del usuario).

## 4. Diseño por módulo

### 4.1 Server

- `motion/bundle_cache.py`: `key(src: Path, lock: Path) -> str` (sha256 de rutas relativas y contenidos, en orden), `folder(key)`, `prune(keep)`.
- `motion/render_main.py`: si existe la carpeta de la clave, pasa `--bundle`; si no, pide a `render.mjs` que la escriba ahí (`--bundle-out`).
- `services/motion_still.py`: `RESOURCE = 'cpu'`; `validate` reutiliza `motion_render.validate` y suma `frames`; `build_command` con `--still`; `result` con las rutas de los PNG.
- `api/routes/motion.py`: `GET /motion/compositions` con `catalog.load()` y `engine.ready()`; registrada como las demás rutas.

### 4.2 Client: `client/src/features/motion/`

| Archivo | Qué hace |
| :--- | :--- |
| `schemaFields.ts` | `schemaFields(schema) -> Field[]` (D-3) y `toProps(values)` |
| `PropsForm.tsx` | un control de `shared/components` por `Field`; el JSON anidado valida al salir del campo |
| `MediaInputs.tsx` | narración, palabras y música desde la Biblioteca (`features/library`, filtrado por tipo) o un archivo, solo si la composición los pide en `requires` |
| `StillPreview.tsx` | encola `motion.still` con los cuadros 0, mitad y final −45, muestra los PNG |
| `MotionPage.tsx` | estados de AC-5, selector de composición y formato, «Vista previa», «Renderizar» y el resultado con `<video>` |
| `useMotion.ts` | `useQuery(['motion','compositions'])` y las mutaciones de los dos trabajos |

`app/nav.ts`: `{ id: 'motion', group: t('nav.group.generate'), label: t('nav.motion'), icon: 'video' }` después de Música (ícono que ya exista en `UIIcon`; si no hay uno de video, se agrega).

`features/engines/EngineCard.tsx`: si `engine.accept_license`, el botón de instalar abre `LicenseDialog` (se mueve a `shared/components` si dos features lo usan, según `ui-components.md`).

## 5. Textos

| Clave en `messages/{es,en,pt}.json` | Texto en es |
| :--- | :--- |
| `nav.motion` | Motion |
| `motion.title` | Videos de motion |
| `motion.composition` | Composición |
| `motion.format` | Formato |
| `motion.format.16x9` / `9x16` / `4x5` / `1x1` | Horizontal 16:9 / Vertical 9:16 / Retrato 4:5 / Cuadrado 1:1 |
| `motion.media.narration` / `words` / `music` | Narración / Palabras con tiempos / Música |
| `motion.preview` | Vista previa |
| `motion.render` | Renderizar |
| `motion.engine_missing` | Para hacer videos de motion falta el motor Remotion. |
| `motion.install` | Instalar Remotion |
| `motion.json_invalid` | Este campo debe ser JSON válido. |
| `error.invalid_still_frames` | Los cuadros de la vista previa deben estar entre 0 y {last}. |
