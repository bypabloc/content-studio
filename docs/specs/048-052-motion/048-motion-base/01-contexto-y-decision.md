# Spec 048: contexto y decisión

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `048-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-048/` o `tmp/spec-048/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Precondición

No aplica: es la primera spec del lote. Antes del primer commit, comprobar que la guía está en `dev`:

```bash
git cat-file -e origin/dev:docs/research/remotion-video/README.md || echo FALLA
```

## 2. Contexto

content-studio genera narración, música instrumental, subtítulos y cortes, y tiene un editor no destructivo hecho con ffmpeg. No sabe hacer motion graphics: títulos que entran letra por letra, contadores, tarjetas, maquetas de chat o transiciones con diseño. La guía [`docs/research/remotion-video/`](../../../research/remotion-video/README.md) documenta cómo se hacen con Remotion (React que se renderiza cuadro a cuadro) y cómo se imita un estilo de referencia midiendo color, tipografía, tiempos y sonido. Esta spec trae esa capacidad con un primer tema completo.

### Términos

| Término | Significado | En el código |
| :--- | :--- | :--- |
| Composición | Video de Remotion con id, tamaño, fps, duración y props validadas por zod | `<Composition id=…>` en `server/motion/src/Root.tsx` |
| Tema | Tokens medidos + componentes que solo leen esos tokens + mapa de sonido | `server/motion/src/themes/violet-night/` |
| Catálogo | Lista de composiciones con sus formatos y el esquema JSON de sus props | `server/motion/catalog.json` |
| Lienzo | Superficie de diseño de 1080×1920 que `Stage` escala a cada formato | `VN_CANVAS`, `Stage.tsx` |
| Formato | Relación de aspecto de salida: `16x9`, `9x16`, `4x5`, `1x1` | `FORMATS` en `content_studio/motion/catalog.py` |

### Hallazgos de la exploración

- **Un tipo de trabajo es un módulo con `RESOURCE`, `validate` y `build_command`.** `server/src/content_studio/services/registry.py` (`SERVICES`); `editor_render.py` y `mix_render.py` son trabajos de CPU que relanzan un `*_main` y devuelven `result.json` con `result(output_dir)`.
- **Las recetas solo conocen pasos de Python.** `engines/recipes.py` (`STEP_FIELDS`: `python`, `venv`, `pip`, `git`, `hf`, `download`, `verify`) exige empezar con `python`, tener un `venv` y terminar con `verify`; la familia sale de una tupla cerrada (`narration`, `music`, `system`, `transcription`, `vision`, `assistant`, `diarization`).
- **`download` ya baja un zip fijado y lo verifica con sha256.** `engines/steps.py` (`_fetch`); `llama-cpp.json` lo usa para binarios. Sirve para Node portable.
- **La aceptación de licencia existe, pero solo para motores de narración.** `engines/installer.py` (`commercial`, `check_license`) consulta `narration.engines.registry.ENGINES` y el setting `license.accepted.<motor>`; la API responde 409 `engine_license_required` (`api/routes/engines.py`).
- **El bundle del instalador copia todo lo versionado bajo `server/`** salvo `server/tests/` (`devtools/bundle.py`, `stage_app`): un proyecto en `server/motion/` viaja sin tocar el bundle.
- **El validador de tamaño ya cubre TSX y MJS en cualquier carpeta** (`tests/validators/file-size.json`, categoría `source`: 300 líneas).
- **El server no tiene numpy** (`server/pyproject.toml`): lo que corra en el server sin un venv de motor usa stdlib.
- **`media/normalize.py` normaliza el audio de un video y copia el stream de video** (`-c:v copy`); lo usa la spec 050.
- **Medido en el caso de la guía (2026-11):** el catálogo de un tema de 47 s renderiza en ~2 min a 1080×1920 en CPU; solo SFX da ~-19 LUFS integrados.

## 3. Solución

- Un motor `remotion` (familia nueva `motion`) con Node portable, `npm ci` de un lock versionado y el navegador headless de Remotion, con la licencia aceptada antes de instalar.
- Un proyecto Remotion en `server/motion/`: `Root.tsx`, el tema violet-night (tokens, componentes, sonido) y la composición `violet-night-catalog`; `catalog.json` generado desde zod.
- `content_studio/motion/`: catálogo, SFX sintetizados y `render_main`; el servicio `motion.render` y `uv run studio motion render`.
- Una regla `.agents/rules/motion.md`, la skill oficial de Remotion fijada y un validador que hace cumplir las reglas del código de animación.

Cada decisión pasó la escalera de plan-format.md §0.

- **D-1: motor bajo demanda con licencia aceptada** — la licencia gratuita de Remotion cubre a individuos y equipos de hasta 3 personas, y en una app distribuida cada organización usuaria cuenta para su propio límite; instalarlo bajo demanda con el aviso deja la decisión en quien lo usa. Se descarta incluirlo en el instalador porque distribuiría Remotion a todos sin aviso, y «solo desarrollo» porque la app instalada no podría usarlo (usuario, 2026-12-01).
- **D-2: violet-night como primer tema** — es la familia más general de la guía (historia de producto con narración abajo, tarjetas, contadores y maquetas de chat) y encaja con narración y subtítulos de la spec 050. Se descartan «Señal» (tokens de la app) y las otras siete familias (usuario, 2026-12-01; las demás quedan en [02-next/11](../../../process/02-next/11-motion-mas-temas.md)).
- **D-3: Node portable fijado** — un zip de nodejs.org (`node-v<versión>-win-x64.zip`, la LTS 24 vigente al ejecutar, con el sha256 de su `SHASUMS256.txt`) bajado con el paso `download` que ya existe. Se descarta Node del sistema (versión impredecible) y winget (`system/tools.py` pediría otra herramienta global para un solo motor). Bun se descarta porque Remotion no lo garantiza para `renderMedia`.
- **D-4: paso `npm`** — campos `project` (ruta relativa desde la raíz del server: `motion`), `into` (`app`) y `node` (ruta relativa del `node.exe` extraído). Copia `package.json` y `package-lock.json`, corre `node <npm-cli.js> ci --no-audit --no-fund` y `node node_modules/@remotion/cli/remotion-cli.js browser ensure`. Se descarta un `git` + `npm install` (sin lock) y versionar `node_modules`.
- **D-5: fuentes en `server/motion/`, dependencias en el motor** — `render.mjs` llama a `bundle({entryPoint, webpackOverride})` y agrega `<motor>/app/node_modules` a `resolve.modules`, así editar un tema no pide reinstalar. Se descarta copiar las fuentes al instalar (cada cambio obligaría a reinstalar) y un `node_modules` en el checkout (bun escribiría en el principal desde un worktree).
- **D-6: `render.mjs` propio** — la API de Node da `onProgress` exacto; el script imprime `{"progress": 0.42, "stage": "rendering"}` por línea y `render_main` lo traduce a `progress.emit`. Se descarta `npx remotion render` porque su salida de avance es texto para humanos.
- **D-7: un lienzo por tema y `format` como prop** — `calculateMetadata` fija ancho y alto (`16x9` 1920×1080, `9x16` 1080×1920, `4x5` 1080×1350, `1x1` 1080×1080) y `Stage` escala el lienzo (por ancho en 9:16; por alto y centrado en el resto; fondo a sangre). Se descarta una composición por formato (cuadruplica el catálogo).
- **D-8: SFX sintetizados con stdlib** — `motion/sfx.py` genera los 11 sonidos del mapa de violet-night (`pan`, `land`, `reveal`, `pop`, `type`, `click`, `rise`, `count`, `chime`, `page`, `switch`) con senos, ruido filtrado y envolventes, deterministas, en `<motor>/sfx/violet-night/`. Se descarta versionar WAV (el `pre-commit` rechaza audio) y bajar SFX de terceros (licencias por archivo).
- **D-9: `catalog.json` versionado** — `scripts/catalog.mjs` lo escribe desde los esquemas zod con `z.toJSONSchema`; Python valida contra él sin Node, y `-m local` comprueba que esté al día. Se descarta leer el esquema arrancando Node en cada `validate`.
- **D-10: validador en lugar de hook** — `tests/validators/test_motion_sources.py` corre en el `pre-commit` para todos los agentes y para personas. Se descarta un hook de Claude Code (no cubre Codex, Antigravity ni ediciones a mano) y `@remotion/eslint-plugin` (otra cadena de lint solo para una carpeta).
- **D-11: skill oficial fijada** — copia de la skill de buenas prácticas de Remotion de su repositorio oficial, a un commit fijo y con su licencia, en `.agents/skills/remotion/` y su espejo en `.claude/skills/remotion/`. Se descarta `npx remotion skills add` en cada clon (no es reproducible ni pasa por `devtools rules`).
- **D-12: CPU** — Remotion renderiza con Chrome headless; no carga modelos. `RESOURCE = 'cpu'`, como `editor.render`.

## 4. Fuera de alcance

- Las otras siete familias y los componentes de violet-night que no entran en la lista de 02 §4.3: [02-next/11-motion-mas-temas](../../../process/02-next/11-motion-mas-temas.md).
- Medir referencias y convertirlas en temas: spec 049.
- Narración, música, subtítulos por palabra y sonoridad a -14 LUFS: spec 050.
- Sección de la app, vista previa y aceptación de la licencia desde la UI: spec 051.
- Herramientas MCP: spec 052.
- Render en GPU (`--gl=angle`), render distribuido y Lambda: no se planea.
- Fuentes sin red: [PENDING/048-fuentes-sin-red](../../../process/PENDING/README.md) (ficha que crea esta spec).

## 5. Criterios de aceptación

- **AC-1**: WHEN se carga `engines/recipes/remotion.json` THEN valida con familia `motion`, `license` de Remotion, `accept_license: true`, un paso `download` de Node con sha256 y un paso `npm`; y WHEN un paso `npm` trae un campo desconocido o una ruta con `..` THEN `validate` lanza `ValueError`.
- **AC-2**: Given un paso `npm` When `execute_step` lo corre THEN copia `package.json` y `package-lock.json` de `server/motion/` a `<familia>/app/` y ejecuta, en ese orden y con el `node.exe` de la receta, `npm ci --no-audit --no-fund` y `remotion browser ensure`, sin heredar `HF_TOKEN`.
- **AC-3**: Given `license.accepted.remotion` sin aceptar When se pide instalar `remotion` por la API o por `studio engines install remotion` THEN falla con `engine_license_required`; WHEN se pasa `--accept-license` THEN guarda el setting y sigue; `studio engines list` muestra `accept_license: true`.
- **AC-4**: WHEN un archivo de `server/motion/src/` usa `Math.random`, `@keyframes`, `animation:`, `transition:`, `setTimeout`, `setInterval` o un color hex fuera de `tokens.ts` THEN `tests/validators/test_motion_sources.py` falla con archivo y línea; con el tema de esta spec pasa.
- **AC-5**: WHEN se lee `server/motion/catalog.json` THEN cada composición tiene `id` único, `theme`, `fps` 30, `durationInFrames` > 0, `formats` dentro de `16x9`, `9x16`, `4x5`, `1x1` y `props` como esquema JSON de tipo `object`; y con el motor instalado, `node scripts/catalog.mjs --check` sale con 0.
- **AC-6**: WHEN `motion.sfx.ensure(carpeta)` corre dos veces THEN deja los 11 WAV del mapa (mono, 16 bits, 48 kHz), con bytes idénticos entre corridas, duración entre 15 ms y 2,5 s y pico de muestra ≤ -1 dBFS; si ya existen con el mismo contenido, no los reescribe.
- **AC-7**: WHEN `motion_render.validate` recibe una composición que no está en el catálogo, un formato no admitido, `props` que no es objeto o el motor sin instalar THEN devuelve `unknown_composition`, `unknown_motion_format`, `invalid_motion_props` o `motion_engine_missing`; con parámetros válidos, `build_command` arma `python -m content_studio.motion.render_main` con `--composition`, `--format`, `--props` y `--out-dir`.
- **AC-8**: Given un `node` simulado que imprime avance JSON When corre `render_main` THEN emite el avance con `progress.emit`, deja `<composición>-<formato>.mp4` y `result.json` con `path`, `width`, `height`, `fps` y `duration_s`, y sale con 0; si Node sale con error, sale con 3 y `result.json` no existe.
- **AC-9**: WHEN se corre `uv run studio motion render --composition violet-night-catalog --format 9x16` y `--format 4x5` THEN `out/motion/<AAAA-MM-DD>-<id>-violet-night-catalog/` tiene un MP4 H.264 de 1080×1920 (y 1080×1350), 30 fps, con la duración del catálogo ±1 cuadro y una pista de audio con los SFX; la hoja de contacto muestra los componentes de 02 §4.3 sin cortes ni texto fuera del lienzo.
- **AC-10**: WHEN se corren `python -m devtools rules` y `python -m devtools agent-context` THEN la regla `motion.md` y la skill `remotion` están sincronizadas entre `.agents/` y `.claude/` y ningún agente pasa su límite de contexto.

## 6. Debe sonar / no debe sonar

| Salida | Debe | No debe |
| :--- | :--- | :--- |
| `out/motion/…/violet-night-catalog-9x16.mp4` | SFX en los momentos de su animación (pop al aparecer, aire en los paneos, tic al escribir), pico ≤ -1 dBTP, sonoridad integrada mayor que -30 LUFS | clipping, chasquidos al inicio o al final de cada efecto, silencio total |
| `<motor>/sfx/violet-night/*.wav` | cortos, limpios, con ataque y caída sin clic | ruido de fondo continuo, picos sobre -1 dBFS |
