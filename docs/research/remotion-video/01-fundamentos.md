# 1. Fundamentos de Remotion

Remotion convierte componentes de React en video. Cada cuadro es un render de React en un Chrome sin interfaz; Remotion captura la imagen y la codifica con FFmpeg. La consecuencia práctica: **un video es código**, así que el texto y las cifras salen exactos, se versionan con git, se parametrizan con props y un agente de código puede escribirlos.

## 1.1 Estado (diciembre de 2026)

| Tema | Dato |
| :--- | :--- |
| Versión | `remotion` 4.0.548 en npm (2026-12-01). Todas las piezas `@remotion/*` van **en la misma versión exacta** |
| Remotion 5.0 | Anunciado en la documentación (algunos valores por defecto cambian, p. ej. `validateFontIsLoaded` de `fitText`), sin fecha |
| Licencia | Propia, de código visible. **Free License**: individuos y empresas de hasta 3 personas, uso comercial incluido. Más grandes: *Creators* 25 USD/mes por asiento, *Automators* 0,01 USD por render (mínimo 100 USD/mes), *Enterprise* desde 500 USD/mes |
| Regla de conteo | Si el cliente recibe solo el MP4, cuenta el equipo de quien produce. Si el cliente recibe u opera el proyecto de Remotion, se suman sus personas |
| Requisitos | Node LTS. Remotion descarga su propio Chrome Headless Shell y trae FFmpeg y ffprobe desde la v4: no hace falta instalarlos aparte |
| Alternativa | HyperFrames (HTML + GSAP, Apache 2.0): popular, con ~450 bloques y una skill que reconstruye videos de referencia, pero sigue antes de la 1.0 y tuvo bugs abiertos en Windows. Las dos comparaciones independientes encontradas (una corrida cada una) favorecen a Remotion en tiempo y costo |

## 1.2 Modelo mental

```text
Root.tsx ──registra──▶ <Composition id, component, width, height, fps, durationInFrames, schema, defaultProps>
                            │
                            ▼
        componente React ── useCurrentFrame() ──▶ estilo calculado para ESE cuadro
                            │
        Studio (vista previa)   CLI / Node (render)   Player (embebido)   web-renderer (en el navegador)
```

* **El cuadro es la única fuente de tiempo.** Toda animación se calcula a partir de `useCurrentFrame()`. Nada de `transition`, `@keyframes`, clases `animate-*` de Tailwind, `setTimeout` ni `requestAnimationFrame`: el render toma cuadros en desorden y en paralelo, y esas animaciones parpadean o salen vacías.
* **Determinismo.** `Math.random()` hace temblar el video entre cuadros; se usa `random('semilla')` de `remotion`.
* **El tiempo es local.** Dentro de un `<Sequence from={90}>`, `useCurrentFrame()` vuelve a empezar en 0. Por eso los componentes reciben `at` (cuadro de entrada) local a su escena.

## 1.3 Primitivas que se usan siempre

| Primitiva | Para qué | Ejemplo |
| :--- | :--- | :--- |
| `interpolate(frame, [a, b], [x, y], opts)` | Mapear el cuadro a un valor | `interpolate(f, [0, 8], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)})` |
| `spring({frame, fps, config})` | Movimiento con física (rebote) | `spring({frame: f - 12, fps, config: {damping: 11, stiffness: 220, mass: 0.6}})` |
| `Easing` | Curvas: `in`, `out`, `inOut`, `bezier(x1, y1, x2, y2)` | `Easing.bezier(0.7, 0, 0.25, 1)` para un latigazo |
| `interpolateColors` | Pasar de un color a otro | gris → acento letra por letra |
| `<Sequence from durationInFrames>` | Ubicar un bloque en el tiempo | escenas que se solapan |
| `<Series>` / `<TransitionSeries>` | Escenas una tras otra, con o sin transición | ver §1.5 |
| `<AbsoluteFill>` | Capa a pantalla completa | fondo, escena |
| `staticFile('sfx/tick.wav')` | Archivo de `public/` | audio, fuentes, imágenes |
| `random('seed-3')` | Aleatorio estable | partículas, bokeh, estrellas |
| `calculateMetadata` | Duración o tamaño según las props | un video cuya duración sale del guion |

## 1.4 Paquetes oficiales útiles

| Paquete | Qué aporta |
| :--- | :--- |
| `@remotion/transitions` | `TransitionSeries` con `fade`, `slide`, `wipe`, `flip`, `clockWipe`, `iris` y presentaciones propias; tiempos `linearTiming` y `springTiming`; `TransitionSeries.Overlay` pone algo **sobre** el corte sin acortar el timeline |
| `@remotion/effects` | Efectos de píxel (desenfoque, brillo, *light leak* y otros, más `createEffect()` para los propios). Solo en componentes que aceptan `effects`: `<Solid>`, `<Img>`, `<Video>`, `<CanvasImage>`, `@remotion/shapes` o cualquier HTML dentro de `<HtmlInCanvas>`. El texto DOM normal no los acepta: ahí se usan `text-shadow`, `box-shadow` y `filter` |
| `@remotion/google-fonts` | `loadFont('normal', {weights: ['700'], subsets: ['latin']})` y `waitUntilDone()`. Sin argumentos carga todo y puede vencer el tiempo de espera |
| `@remotion/layout-utils` | `measureText` y `fitText`: medir antes de dibujar para que un título no se parta mal |
| `@remotion/paths` | `evolvePath(progreso, d)` y `getLength`: íconos y líneas que se dibujan trazo a trazo |
| `@remotion/media` | `<Audio>` y `<Video>` con `volume` (número o función del cuadro), `loop`, `trimBefore` |
| `@remotion/captions` | Tipo `Caption`, `parseSrt`, `parseVtt`, `createTikTokStyleCaptions` (agrupa palabras en páginas; `combineTokensWithinMilliseconds` y, desde 4.0.514, `breakOnSilenceAfterMilliseconds`). La transcripción viene de afuera: whisper.cpp, Whisper en WebGPU, la API de OpenAI o ElevenLabs |
| `@remotion/sfx` | URLs de efectos con el pico a -3 dB. Revisa la licencia de cada archivo en su página antes de usarlo: los sonidos «meme» vienen de terceros |
| `zod` + `@remotion/zod-types` | Esquema de props editable en Studio (`zColor`, `zTextarea`). Desde 4.0.516, Studio infiere controles básicos de `defaultProps` sin esquema |
| `@remotion/player` | `<Player component inputProps durationInFrames fps compositionWidth compositionHeight controls loop autoPlay>` en cualquier app React; no usa `<Composition>` |
| `@remotion/renderer` + `@remotion/bundler` | Render desde Node: `bundle`, `selectComposition`, `renderMedia`, `renderStill`, `openBrowser` para reutilizar el navegador entre renders |
| `@remotion/web-renderer` | Render en el navegador con WebCodecs (estable desde 4.0.491), sin bundle; admite solo un subconjunto de etiquetas y CSS (`canRenderMediaOnWeb()` lo comprueba) |
| `@remotion/lambda` | Render distribuido en AWS |

Los paquetes se agregan con `npx remotion add <paquete>`, que fija la misma versión que el resto.

## 1.5 Escenas: tres formas de encadenarlas

| Forma | Cuándo | Costo |
| :--- | :--- | :--- |
| `<Series>` con cortes secos | Escenas independientes | Ninguno |
| `<TransitionSeries>` con `slide`, `wipe` o `fade` | Cortes con movimiento; admite `motionBlur` en la transición | La transición **acorta** el total: las dos escenas se pisan |
| `<Sequence>` solapadas a mano | Estilos de «cámara continua»: lo que sale se desenfoca mientras lo que entra se enfoca | Hay que llevar las cuentas en un `timeline.ts` |

```tsx
import {linearTiming, springTiming, TransitionSeries} from '@remotion/transitions';
import {slide} from '@remotion/transitions/slide';
import {wipe} from '@remotion/transitions/wipe';

export const Video: React.FC = () => (
  <TransitionSeries>
    <TransitionSeries.Sequence durationInFrames={120}><Hook /></TransitionSeries.Sequence>
    <TransitionSeries.Transition presentation={slide({direction: 'from-right'})} timing={springTiming({config: {damping: 200}, durationInFrames: 12})} />
    <TransitionSeries.Sequence durationInFrames={150}><Datos /></TransitionSeries.Sequence>
    <TransitionSeries.Transition presentation={wipe()} timing={linearTiming({durationInFrames: 10})} />
    <TransitionSeries.Sequence durationInFrames={90}><Cierre /></TransitionSeries.Sequence>
  </TransitionSeries>
);
```

Entre dos escenas va **una** transición **o** un overlay, no los dos: un *light leak* se pone en un corte seco.

## 1.6 Cuatro maneras de producir el archivo

| Vía | Comando o API | Cuándo |
| :--- | :--- | :--- |
| Studio | `npx remotion studio` | Vista previa, props editables, efectos en el inspector |
| CLI | `npx remotion render src/index.ts <id> out/v.mp4 --codec=h264 --crf=18` · `npx remotion still src/index.ts <id> out/cover.png --frame=160` | Lo habitual desde un agente |
| Node | `bundle` → `selectComposition` → `renderMedia` / `renderStill` | Un servidor o una cola de trabajos; el `remotion.config.ts` **no** aplica aquí: las opciones van en la llamada |
| Navegador | `renderMediaOnWeb()` | Sin servidor, con las limitaciones del web-renderer |

Flags del CLI que más se usan: `--props=props.json` (en las consolas de Windows el JSON en línea pierde las comillas: usa un archivo), `--scale=0.4` y `--muted` para borradores, `--frames=0-90`, `--concurrency=50%`, `--image-format=jpeg` (más rápido; PNG solo si hace falta transparencia), `--codec=prores --prores-profile=4444` o `--codec=vp9 --pixel-format=yuva420p --image-format=png` para un overlay con canal alfa, `--bundle-cache=false` si corren renders en paralelo y se pisan la caché.

```ts
// render.mts: un render por archivo de props, reutilizando el navegador
import {bundle} from '@remotion/bundler';
import {openBrowser, renderMedia, renderStill, selectComposition} from '@remotion/renderer';

const serveUrl = await bundle({entryPoint: 'src/index.ts'});
const browser = await openBrowser('chrome');
for (const job of jobs) {
  const composition = await selectComposition({serveUrl, id: job.id, inputProps: job.props, puppeteerInstance: browser});
  await renderMedia({composition, serveUrl, codec: 'h264', outputLocation: job.out, inputProps: job.props, puppeteerInstance: browser});
  await renderStill({composition, serveUrl, output: job.cover, frame: job.coverFrame, inputProps: job.props, puppeteerInstance: browser});
}
await browser.close({silent: false});
```

## 1.7 Agentes de código: lo oficial

* La documentación está pensada para agentes: cualquier página se lee en Markdown agregando `.md` a la URL.
* **Skills oficiales** (`remotion-dev/skills`): `remotion-best-practices` (las abarca a todas), `remotion-create`, `remotion-markup`, `remotion-studio`, `remotion-render` (también exporta a OpenTimelineIO), `remotion-captions`, `remotion-multimedia`, `remotion-elements` (componentes reutilizables de bibliotecas de Elements), `remotion-interactivity`, `remotion-maps`, `remotion-saas`, `remotion-docs` (busca en la documentación), `remotion-license`, `remotion-upgrade`.
* Instalación: dentro del proyecto `npx remotion skills add`; fuera, `npx skills add remotion-dev/skills` o `gh skill install remotion-dev/skills`; proyecto nuevo con todo: `npx create-video@latest --skills`. Instálalas **a nivel de proyecto**, para que no carguen en otros repositorios; reinicia la sesión del agente después de instalar.
* Reglas de las skills que conviene conocer: diseñar «un video, no una página web»; mínimos a 1080 px de ancho de 84 px para títulos y 44 px para texto de apoyo; texto clave a 80 px de los lados y 100 px de arriba y abajo; abrir Studio apenas el proyecto corre y **no renderizar si nadie lo pidió**.
* El MCP de Remotion se apagó en octubre de 2026; la vía vigente es `/remotion-docs`.

## 1.8 Errores típicos del agente (y cómo se previenen)

| Error | Síntoma | Prevención |
| :--- | :--- | :--- |
| Animaciones CSS o de Tailwind | Parpadeos, cuadros vacíos | Regla escrita + revisión de stills; `@remotion/eslint-plugin` |
| `Math.random()` | Partículas que tiemblan | `random('seed')` |
| `loadFont()` sin argumentos | Timeout al renderizar | Pesos y subconjunto explícitos |
| Medir texto antes de que cargue la fuente | Anchos falsos, títulos partidos | `waitUntilDone()` antes de `measureText`/`fitText` |
| Assets fuera de `public/` o sin `staticFile` | 404 en el render | Regla escrita |
| Composición sin registrar en `Root.tsx` | «Composition not found» | Checklist |
| Toca muchos archivos a la vez | Diffs imposibles de revisar | Un paso por commit |
| Texto largo con salto automático | Títulos con una palabra huérfana | Medir y `whiteSpace: 'nowrap'` |
| Motion blur en la vista previa | Studio falla (`cleanupRequested`) mientras el render funciona | Activarlo solo al renderizar |
| `tsc` y el render pasan, Studio falla | Errores que solo aparecen en la vista previa | Abrir cada composición en Studio con un navegador automatizado antes de entregar |
