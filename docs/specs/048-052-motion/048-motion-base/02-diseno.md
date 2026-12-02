# Spec 048: diseño

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `048-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-048/` o `tmp/spec-048/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Flujo antes y después

```mermaid
flowchart TD
    A["studio engines install remotion"] -->|"sin licencia aceptada [AC-3]"| X["engine_license_required"]
    A -->|"--accept-license [AC-3]"| B["receta remotion.json [AC-1]"]
    B --> C["download: Node portable (sha256)"]
    C --> D["npm: npm ci + remotion browser ensure [AC-2]"]
    D --> E["verify: node --version"]
    F["studio motion render --composition --format --props"] --> G["motion_render.validate [AC-7]"]
    G -->|"error"| Y["exit 2 con el código"]
    G --> H["cola: trabajo motion.render (CPU)"]
    H --> I["render_main: sfx.ensure [AC-6] + node render.mjs [AC-8]"]
    I --> J["out/motion/AAAA-MM-DD-id-slug/composición-formato.mp4 + result.json [AC-9]"]
```

## 2. CLI y API

| Superficie | Entrada | Salida | Errores |
| :--- | :--- | :--- | :--- |
| `uv run studio engines install remotion [--accept-license]` | flag nuevo `--accept-license` (solo guarda `license.accepted.<motor>` para motores con `accept_license`) | motor en `<motores>/remotion/motion/` | exit 2 `engine_license_required` |
| `uv run studio motion render --composition ID [--format 9x16] [--props props.json]` | `--format` por defecto el primero de `formats`; `--props` es un JSON con un objeto | `out/motion/<AAAA-MM-DD>-<id>-<composición>/<composición>-<formato>.mp4`, `result.json`, `params.json` | exit 2 con `unknown_composition`, `unknown_motion_format`, `invalid_motion_props`, `motion_engine_missing` |
| `uv run studio motion list` | ninguna | JSON por línea: `id`, `theme`, `formats`, `duration_s` | ninguno |
| `POST /jobs` con `kind: motion.render` | `{"composition", "format", "props"}` | el trabajo encolado | `error.<código>` de arriba |

La ayuda y los flags del CLI van en inglés (`textos-e-idioma.md`).

## 3. Datos y migración

Sin migración de la base: la licencia usa el setting que ya existe (`license.accepted.remotion`).

Receta `server/src/content_studio/engines/recipes/remotion.json`:

```json
{
  "engine": "remotion",
  "family": "motion",
  "size_gb": 0.6,
  "vram_gb": 0,
  "cpu": true,
  "license": "Remotion License (free for individuals and companies of up to 3 people)",
  "accept_license": true,
  "steps": [
    {"kind": "python", "version": "3.15"},
    {"kind": "venv", "path": ".venv-motion"},
    {"kind": "download", "url": "https://nodejs.org/dist/v<24.x.y>/node-v<24.x.y>-win-x64.zip", "sha256": "<de SHASUMS256.txt>", "extract": "node"},
    {"kind": "npm", "project": "motion", "into": "app", "node": "node/node-v<24.x.y>-win-x64/node.exe"},
    {"kind": "verify", "import": "json", "run": ["node/node-v<24.x.y>-win-x64/node.exe", "--version"]}
  ]
}
```

Los `<24.x.y>` y el sha256 se llenan al ejecutar con la LTS 24 vigente (D-3) y quedan en la ficha de WARNING. El `venv` es obligatorio en toda receta (`recipes.validate`); aquí solo sirve al paso `verify`.

`params.json` de un trabajo: `{"composition": "violet-night-catalog", "format": "9x16", "props": {...}}`.

## 4. Diseño por módulo

### 4.1 Recetas y pasos: `server/src/content_studio/engines/`

- `recipes.py`: `'motion'` en la tupla de familias; `STEP_FIELDS['npm'] = {'project': _relative, 'into': _relative, 'node': _relative}`; campo opcional de nivel superior `accept_license: bool` (por defecto `False`) en `Recipe`.
- `steps.py`: `_npm(step, home, env)` copia `package.json` y `package-lock.json` de `paths.ROOT / 'server' / step['project']` a `home / step['into']` y corre con `_run` los dos comandos de D-4 con `cwd=home / step['into']`. `npm-cli.js` está en `<carpeta de node>/node_modules/npm/bin/npm-cli.js` del zip.
- `installer.py`: `commercial(engine)` no cambia; `check_license` también exige el setting cuando `recipes.load(engine).accept_license`. `list_engines` agrega `accept_license`.
- `cli/main.py` (`engines install`): flag `--accept-license`; si la receta tiene `accept_license`, imprime la licencia y la URL `https://www.remotion.dev/license` y guarda el setting.

### 4.2 Proyecto Remotion: `server/motion/`

```text
server/motion/
├── package.json          # versiones exactas: remotion, @remotion/{cli,bundler,renderer,google-fonts,transitions,paths} 4.0.548, react, react-dom, zod, typescript
├── package-lock.json     # lo genera npm al ejecutar F2 con el Node de la receta
├── tsconfig.json
├── catalog.json          # generado por scripts/catalog.mjs (D-9)
├── scripts/
│   ├── render.mjs        # D-5 y D-6: bundle + selectComposition + renderMedia; avance JSON por línea
│   └── catalog.mjs       # escribe o comprueba (--check) catalog.json
└── src/
    ├── index.ts          # registerRoot(Root)
    ├── Root.tsx          # una <Composition> por pieza, con schema y calculateMetadata (D-7)
    ├── formats.ts        # FORMATS: 16x9, 9x16, 4x5, 1x1 → ancho y alto
    ├── compositions/VioletNightCatalog.tsx
    └── themes/violet-night/   # 02 §4.3
```

`render.mjs` recibe `--entry`, `--composition`, `--props <archivo>`, `--public-dir`, `--modules <motor>/app/node_modules` y `--out`; usa `codec: 'h264'`, `crf: 18`, `audioCodec: 'aac'` y la concurrencia por defecto. Imprime `{"progress": n, "stage": "bundling|rendering|encoding"}` por línea y `{"done": "<ruta>"}` al final; un error sale con exit 1 y el mensaje en stderr. La versión de zod es la que pide Remotion 4.0.548 en su documentación de esquemas.

### 4.3 Tema violet-night: `server/motion/src/themes/violet-night/`

Lienzo de 1080×1920 (píxeles de la referencia × 1,5). Los valores salen de la ficha de la familia medida para la guía; cada número de `tokens.ts` lleva en un comentario cómo se midió.

| Rol | Valor |
| :--- | :--- |
| Fondo / bordes | `#0E0E10` / `#0A0A0B` |
| Bruma violeta | `#1C1A25` (núcleo `#2A2540`), elipse abajo al centro (50 %, 80 %) y otra arriba a la izquierda; deriva con seno (períodos de 140 a 230 cuadros) |
| Texto / narración / kicker / apagado | `#FFFFFF` / `#E6E5EA` / `#A3A2A7` / `#8E8D92` |
| Degradado del titular | `#F9F8FC` → `#8985CB`, letra por letra |
| Violeta: acento / suave / brillo / tachado | `#8985CB` / `#ADA8C8` / `#B9B1DF` / `#9793AC` |
| Tarjeta / elevada / borde / separador / riel | `#18181A` / `#1E1E21` / `rgba(255,255,255,0.07)` / `#2A2A2C` / `#303032` |
| Teléfono: marco / cuerpo / pantalla / cabecera / burbuja / campo | `#37363B` / `#09090B` / `#141416` / `#1C1C1E` / `#3C3B40` / `#252429` |
| Línea de ícono / tenue | `#C8C7CC` / `#6E6D72` |
| Fuente | Inter Tight (400, 500, 600, 700, 800 y cursiva 400) con `@remotion/google-fonts` |
| Tamaños (px a 1080) | narración 70; kicker 36; titular 129 (-0,04 em); contador 160; etiqueta de contador 23 (0,18 em); etiqueta 21 (0,14 em); título de tarjeta 36; texto de tarjeta 29 |
| Radios | tarjeta 24; tarjeta chica 16; burbuja 30; teléfono 96 y pantalla 82 |
| Sombras | tarjeta `0 24px 60px rgba(0,0,0,0.55)`; halo `0 0 46px rgba(185,177,223,0.42)`; brillo de texto `0 0 24px rgba(185,177,223,0.35)` |
| Zonas | margen 45; kicker en y ≈ 356; titular en y ≈ 400–458; contenido entre y 520 y 1400; narración centrada en y ≈ 1491 (ancho 960); firma en y ≈ 1780 |

Movimiento, en cuadros a 30 fps:

| Nombre | Valor |
| :--- | :--- |
| `focusIn` / `focusOut` | 8 cuadros, `Easing.out(Easing.cubic)`, desenfoque 14 → 0 y sube 18 px / 6 cuadros, `Easing.in(Easing.quad)` |
| `settle` | 165 cuadros, `Easing.out(Easing.exp)`: escala 0,72 → 1 (push) o sube 100 px (rise) |
| `panOut` / `panIn` | 14 cuadros, ease-in cúbica, -420 px, desenfoque 16 / 18 cuadros, ease-out cúbica, desde +354 px, desenfoque 16 → 0 en 13 |
| `captionIn` / `captionOut` | 5 / 3 cuadros, desenfoque 10 |
| kicker / palabra del titular / barrido del degradado | 3 cuadros entre palabras / 6 cuadros / 11 cuadros por letra con 1 de desfase |
| `count` | 28 cuadros, `Easing.inOut(Easing.poly(2.4))` |
| `draw` (trazo de ícono) | 21 cuadros, ease-in-out cúbica |
| escritura / burbuja / línea de respuesta | 0,7 caracteres por cuadro / 4 cuadros / 6 cuadros, 8 entre líneas |
| `stamp` | 5 cuadros, escala 1,25 → 1 con desenfoque 6 |

Componentes de esta spec (todos con `at` en cuadros locales y, donde aplica, `outAt`):

| Archivo | Componentes |
| :--- | :--- |
| `tokens.ts`, `fonts.ts`, `motion.ts` | tokens de arriba, `useVioletNightFonts()`, `progress`, `focus`, `settle`, `pan`, `typed` |
| `Stage.tsx`, `Background.tsx`, `Shot.tsx` | `Stage` (D-7), `Background` (bruma), `Shot` (`enter`: focus, pan, rise, none; `exit`: focus, pan, none; `settle`: push, rise, none) |
| `text.tsx` | `Caption` (`chunks: {at, text}[]` con `*negrita*`), `Kicker`, `Headline` (`_degradado_`), `Label`, `Signature` (texto obligatorio, sin valor por defecto) |
| `icons.tsx` | `LineIcon` (`brain`, `document`, `chart`, `play`, `quote`) con `drawFrames`; `Check`, `Sparkle` |
| `chat.tsx` | `Phone` (`typeText`, `typeAt`, `sendAt`), `UserBubble`, `AiReply` |
| `cards.tsx`, `data.tsx` | `NoteCard`, `StatCard`, `Counter` (`from`, `to`, `countAt`, `suffix`, `label`), `ProgressBar`, `Stamp` |
| `sound.ts`, `Sfx.tsx` | mapa tipo → archivo y volumen (`pan` 0,45; `land` 0,7; `reveal` 0,6; `pop` 0,5; `type` 0,3; `click` 0,5; `rise` 0,4; `count` 0,18 cada 3 cuadros; `chime` 0,35; `page` 0,45; `switch` 0,45), `Sfx`, `TypingSfx`, `CountSfx` con `staticFile('sfx/violet-night/<tipo>.wav')` |
| `index.ts` | exporta lo anterior |

Reglas del tema: sin elementos fijos durante el video; violeta solo en palabras clave, etiquetas, subrayados, checks y halos; un tema visual por escena; cambio de escena por paneo (14 + 18 cuadros) o cambio de foco (6–8 cuadros); de 25 a 35 SFX por minuto sin voz, nunca más de dos a la vez.

`compositions/VioletNightCatalog.tsx` (`violet-night-catalog`, 900 cuadros): seis escenas de 150 cuadros con textos de relleno que muestran cada componente de la tabla con su sonido; no se publica.

### 4.4 Server: `server/src/content_studio/motion/`

| Módulo | Contenido |
| :--- | :--- |
| `catalog.py` | `FORMATS`, `load() -> list[dict]` (lee `server/motion/catalog.json`), `find(id)` |
| `engine.py` | `home() -> Path` (carpeta `motion/` del motor `remotion` según `installer.engine_venv`), `node()`, `modules()`, `ready() -> bool` |
| `sfx.py` | `KINDS`, `ensure(folder: Path) -> list[Path]` (D-8), solo stdlib |
| `render_main.py` | `main(argv)`: copia `sfx.ensure(<motor>/sfx/violet-night)` a `public/sfx/violet-night/` del trabajo, corre `render.mjs`, traduce el avance y escribe `result.json`; exit 0, o 3 si Node falla |
| `server/src/content_studio/services/motion_render.py` | `RESOURCE = 'cpu'`, `validate`, `build_command`, `result` (como `editor_render.result`) |
| `server/src/content_studio/cli/motion.py` | `add_parser(sub, db_flag)`: `motion render` (encola con `cli/submit.py`) y `motion list` |

## 5. Textos

| Clave en `messages/{es,en,pt}.json` | Texto en es |
| :--- | :--- |
| `error.unknown_composition` | No existe la composición {composition}. |
| `error.unknown_motion_format` | El formato {format} no existe para esta composición. |
| `error.invalid_motion_props` | Las propiedades del video deben ser un objeto JSON. |
| `error.motion_engine_missing` | Falta el motor Remotion. Instálalo desde Motores. |
| `label.engine.remotion` | Remotion (motion graphics) |
| `license.remotion` | Remotion es gratis para personas y equipos de hasta 3 personas; las empresas más grandes necesitan una licencia de empresa. |
