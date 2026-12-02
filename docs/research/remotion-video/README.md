# Videos con Remotion: guía, imitación de estilos y pruebas de concepto (diciembre de 2026)

Investigación del 2026-12-01. La pregunta: cómo se hacen videos cortos de motion graphics con Remotion y un agente de código, y cómo se toma el lenguaje visual de videos de referencia para volverlo un sistema de componentes reutilizable, sin copiar la identidad de nadie.

**Método**: análisis de un caso real (un proyecto de marca personal que estudió 12 videos de referencia, los agrupó en 8 familias visuales, las replicó como temas de Remotion y produjo una docena de videos con ellos), lectura de la documentación oficial de Remotion en Markdown (`remotion.dev/docs/*.md`, consultada el 2026-12-01) y de las skills oficiales, y búsqueda de fuentes comunitarias. Las cifras del caso real son mediciones de ese proyecto en una laptop con Windows; las de la comunidad se marcan como tales. Lo **no verificado** no se confirmó en una fuente primaria.

## Índice

| Archivo | Tema |
| :--- | :--- |
| [01-fundamentos.md](01-fundamentos.md) | Qué es Remotion, versión y licencia, primitivas, paquetes, formas de renderizar, skills para agentes y errores típicos |
| [02-hacer-videos.md](02-hacer-videos.md) | El flujo de producción con un agente: capas del estilo, estructura, lienzo escalable, zonas seguras, prompt, revisión por etapas, sonido y sonoridad |
| [03-imitar-estilos.md](03-imitar-estilos.md) | Cómo se llegó a los temas, qué se copia y qué no, cómo medir color, tipografía, layout, tiempos y sonido, fichas, familias y el tema en código |
| [04-catalogo-de-efectos.md](04-catalogo-de-efectos.md) | 24 efectos con su técnica y recetas en código |
| [05-casos-de-uso.md](05-casos-de-uso.md) | Tipos de pieza y su tema, carrusel animado, videos por datos, voz con subtítulos, overlays, vista previa embebida, lotes |
| [06-pruebas-de-concepto.md](06-pruebas-de-concepto.md) | Ocho pruebas con pasos, criterios de aceptación y resultados medidos |

## Respuesta corta

1. **Un video de Remotion es React animado desde el cuadro.** Todo se calcula a partir de `useCurrentFrame()` con `interpolate`, `spring` y `Easing`; nada de animaciones CSS ni `Math.random()`. Se previsualiza en Studio, se renderiza con el CLI o desde Node, y se embebe con el Player.
2. **El estilo no va en el prompt.** Va en tres capas: tokens medidos (`tokens.ts`), componentes que solo leen tokens y reglas cortas en un `AGENTS.md`. El prompt de un video solo nombra componentes, props y cuadros.
3. **Imitar es medir.** Cuadros a 2 por segundo y tiras cuadro a cuadro con ffmpeg, colores por k-means y en puntos exactos, fuentes libres elegidas por ancho (±1 %), layout en px escalado, tiempos contados y curvas reconocidas por la forma, y un mapa de eventos de sonido. Cada medida se vuelve un token con su comentario.
4. **Se copia el sistema, no la identidad**: paleta por roles, tipografía equivalente, layout, componentes genéricos, tiempos y carácter sonoro, sí; logos, mascotas, personajes, firma, marca de agua, imágenes y audio de la referencia, no.
5. **Familias, no videos.** 12 referencias dieron 8 temas; el tipo de pieza (lista, tutorial, checklist, costo, comparación, explicación técnica, historia, anuncio) elige el tema.
6. **Revisar barato primero**: borrador a 0,4 de escala sin audio, hoja de contacto, stills a tamaño real, recorrido de Studio con un navegador automatizado, render final y masterización.
7. **El audio es el punto débil sin voz ni música**: solo SFX cortos dan ~-19 LUFS como máximo sin aplastarlos; una base continua lleva la mezcla a -12/-15 LUFS. Los sonidos que faltan se sintetizan (obra propia) o salen de bibliotecas CC0 revisadas una por una.
8. **Licencia**: gratis para individuos y empresas de hasta 3 personas, también para uso comercial; por encima, licencia de empresa. Si una app distribuye Remotion a terceros, cada organización usuaria cuenta para su propio límite.

## Glosario mínimo

| Término | Qué es |
| :--- | :--- |
| Composición | Un video registrado en `Root.tsx` con id, tamaño, fps y duración |
| Cuadro (frame) | Una imagen del video; a 30 fps, 30 por segundo. Toda medida de tiempo de esta guía va en cuadros |
| `at` / `outAt` | Cuadro local de entrada y de salida de un componente dentro de su escena |
| Token | Un valor con nombre (color, tamaño, duración) que los componentes leen en vez de escribirlo |
| Tema | Tokens + fuentes + componentes + sonido + catálogo de una familia visual |
| Catálogo | Composición de demostración que muestra cada componente del tema con textos de relleno |
| Lienzo de diseño (Stage) | Superficie de tamaño fijo que se escala a cada formato |
| Hoja de contacto | Una imagen con muchos cuadros en cuadrícula |
| LUFS | Sonoridad percibida integrada; las redes rondan -14 |
| dBTP | Pico real (entre muestras); ≤ -1 para no saturar al recodificar |
| Light leak | Destello de luz sobre un corte |

## Riesgos y huecos

* **Licencia en producto distribuido**: la Free License cubre a quien produce con hasta 3 personas; una app que instala Remotion para sus usuarios traslada la obligación a cada usuario según su tamaño. Hay que mostrarlo antes de instalar.
* **Player dentro de webviews de escritorio** (Tauri, WebView2): no se encontró documentación ni casos; hay que probarlo.
* **Bun como runtime de Remotion**: no verificado; lo documentado es Node.
* **Sin datos de rendimiento en redes**: ningún estudio mide que este nivel de animación rinda más; se mide pieza por pieza.
* **Música de fondo**: no se encontró una biblioteca gratuita, sin atribución y segura en todas las redes a la vez.
* **Sonido de las referencias con voz**: la relación sonido–animación es estimada.
* **Remotion 5.0**: anunciado sin fecha; cambia valores por defecto. Fija la versión exacta y no actualices en medio de un video.

## Fuentes (consultadas el 2026-12-01 salvo indicación)

Remotion, documentación oficial (cada página también en `.md`):
[docs/ai](https://www.remotion.dev/docs/ai) ·
[docs/ai/skills](https://www.remotion.dev/docs/ai/skills) ·
[docs/ai/claude-code](https://www.remotion.dev/docs/ai/claude-code) ·
[license](https://www.remotion.dev/license) ·
[docs/license/faq](https://www.remotion.dev/docs/license/faq) ·
[docs/transitions/transitionseries](https://www.remotion.dev/docs/transitions/transitionseries) ·
[docs/effects](https://www.remotion.dev/docs/effects) ·
[docs/player/player](https://www.remotion.dev/docs/player/player) ·
[docs/renderer](https://www.remotion.dev/docs/renderer) ·
[docs/renderer/render-media](https://www.remotion.dev/docs/renderer/render-media) ·
[docs/cli/render](https://www.remotion.dev/docs/cli/render) ·
[docs/web-renderer](https://www.remotion.dev/docs/web-renderer) ·
[docs/layout-utils/fit-text](https://www.remotion.dev/docs/layout-utils/fit-text) ·
[docs/captions/api](https://www.remotion.dev/docs/captions/api) ·
[docs/captions/create-tiktok-style-captions](https://www.remotion.dev/docs/captions/create-tiktok-style-captions) ·
[docs/sfx](https://www.remotion.dev/docs/sfx) ·
[docs/schemas](https://www.remotion.dev/docs/schemas) ·
[docs/chrome-headless-shell](https://www.remotion.dev/docs/chrome-headless-shell) ·
[docs/ffmpeg](https://www.remotion.dev/docs/ffmpeg) ·
[docs/troubleshooting/css-animations](https://www.remotion.dev/docs/troubleshooting/css-animations) ·
[docs/troubleshooting/font-loading-errors](https://www.remotion.dev/docs/troubleshooting/font-loading-errors) ·
[elements/overlays/social-safe-zones](https://www.remotion.dev/elements/overlays/social-safe-zones/) ·
[registro de npm](https://registry.npmjs.org/remotion/latest) ·
[github.com/remotion-dev/skills](https://github.com/remotion-dev/skills)

Comparaciones y comunidad (una corrida cada una, sin réplica):
[vanja.io, motion graphics con un agente](https://vanja.io/motion-graphics-claude-code/) (prueba del 2026-10-11) ·
[digitalapplied, video como código](https://www.digitalapplied.com/blog/video-as-code-remotion-agentic-generation-2026) (2026-08-11) ·
[MindStudio, logos y motion graphics](https://mindstudio.ai/blog/remotion-claude-code-animated-logo-reveals-motion-graphics) (2026-07-09) ·
[github.com/heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) ·
[github.com/digitalsamba/claude-code-video-toolkit](https://github.com/digitalsamba/claude-code-video-toolkit)

Legibilidad, accesibilidad y audio:
[WCAG 2.2, 2.3.1 tres destellos](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html) ·
[guías de subtítulos de la BBC](https://clevercast.com/bbc-subtitling-guidelines) ·
[Hopper HQ, tamaño de Reels](https://www.hopperhq.com/blog/instagram-reel-size/) (2026-09-18) ·
[LinkedIn, video sin sonido](https://www.linkedin.com/business/marketing/blog/content-marketing/breaking-the-sound-barrier-for-b2b-video-content) (2017-05-18) ·
[Kenney, Interface Sounds (CC0)](https://kenney.nl/assets/interface-sounds) ·
[Freesound, FAQ de licencias](https://freesound.org/help/faq/)
