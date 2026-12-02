# 5. Casos de uso

Cada caso dice qué pieza resuelve, qué tema o componentes pide y qué cuidar. Los tipos de pieza salen del caso real (una docena de videos para redes); los demás son aplicaciones directas de las mismas técnicas.

## 5.1 Por tipo de pieza (videos cortos para redes)

| Caso | Duración | Tema y componentes | Estructura que funcionó | Cuidado |
| :--- | :--- | :--- | :--- | :--- |
| Explicación técnica de una herramienta o un patrón | 60–70 s | Terminal con órbitas: `TerminalWindow`, `ShellLine`, `ToolRow`, `Pill`, `Stat`, `Dial` | Gancho con titular héroe → «paso a paso» con la terminal grande → la idea clave tachando el error → cómo activarlo → cierre | Comandos ilustrativos rotulados como tales; los reales, copiados tal cual |
| Lista de herramientas o recursos | 40–60 s | Títulos anchos en mayúsculas, «01 · GRATIS», píldora 1/3, lista final | Un golpe de color entero por ítem; cierre con la lista numerada | No usar logos de los productos: ícono genérico + nombre en texto |
| Tutorial por pasos con tiempo | 45–75 s | Cabecera con cuenta regresiva, barra de pasos, caja de subtítulo, final en verde | Paso N de M siempre visible; el verde solo al terminar | El reloj no debe mentir: si dice 30 min, el contenido lo justifica |
| Checklist | 40–60 s | Degradado pastel, maquetas de app blancas, contador de checklist | Un ítem por pantalla, el contador sube | Texto corto por ítem |
| Ahorro o costo que baja | 45–60 s | Libro de cuentas fijo abajo con la cifra que baja como odómetro | La cifra siempre visible; cada escena explica una bajada | Cada cifra con su fuente en una nota al pie |
| Comparación de opciones | 50–75 s | Escenario con foco, pestañas de sección, palabras enmarcadas, conteos | Una pestaña por opción, la misma métrica en todas | Si una métrica no se midió, decirlo en pantalla («sin medir») en lugar de dibujar una barra |
| Historia de producto o caso | 45–60 s | Noche con un acento, celulares con chat, tarjetas, contadores | Problema → decisión → resultado con número | Solo datos confirmados |
| Anuncio llamativo | 30–45 s | Póster ilustrado, sellos, palabra dorada | Un solo mensaje, repetido | El que más se acerca a «plantilla»: dosificar |

Regla general: **el tipo de pieza elige el tema**, no al revés. Una docena de piezas con 8 temas dio variedad sin rediseñar nada.

## 5.2 Video carrusel

Un carrusel de slides (texto exacto por slide) se anima: cada slide es una escena de 3–4 s (entra la etiqueta, luego el título, luego el contenido; las cifras cuentan desde 0) con una transición de 0,3 s y la barra de progreso abajo. 6 slides ≈ 21 s. Del mismo código salen el MP4, el PDF de slides (stills) y la portada.

## 5.3 Video con datos (por props)

El esquema zod define los datos y la composición los dibuja. Un lote de JSON da un lote de videos:

```tsx
export const statSchema = z.object({
  kicker: z.string(), title: z.string(),
  stats: z.array(z.object({value: z.number(), label: z.string(), source: z.string()})).max(4),
  accent: zColor(),
});
export const calculateStatMetadata: CalculateMetadataFunction<z.infer<typeof statSchema>> = ({props}) => ({
  durationInFrames: 90 + props.stats.length * 75,     // la duración sale de los datos
});
```

Usos: reportes mensuales, cifras de un benchmark, un ranking, un resumen de métricas para cada cliente. Con `renderMedia` en un bucle (ver [01-fundamentos.md](01-fundamentos.md) §1.6) y el navegador reutilizado.

## 5.4 Narración con voz y subtítulos sincronizados

Cuando hay voz (grabada o sintetizada), la línea de narración deja de ser texto con tiempos fijos y pasa a seguir la voz:

1. Transcribe con marcas de tiempo por palabra (whisper.cpp, faster-whisper o un servicio).
2. Convierte a `Caption[]` (`{text, startMs, endMs, timestampMs, confidence}`).
3. Agrupa con `createTikTokStyleCaptions({captions, combineTokensWithinMilliseconds: 1200})` y dibuja cada página con su palabra activa resaltada.
4. Los cuadros de las animaciones se anclan a palabras («el sello entra en la palabra *falso*»), no a segundos sueltos.

```tsx
const {pages} = createTikTokStyleCaptions({captions, combineTokensWithinMilliseconds: 1200});
{pages.map((p) => (
  <Sequence key={p.startMs} from={Math.round((p.startMs / 1000) * fps)} durationInFrames={Math.round((p.durationMs / 1000) * fps)}>
    <CaptionPage page={p} />
  </Sequence>
))}
```

Con voz se resuelve además la sonoridad: la mezcla llega a -14 LUFS sin limitar de más (ver [02-hacer-videos.md](02-hacer-videos.md) §2.8).

## 5.5 Gráficos sobre un video existente

Remotion renderiza con canal alfa (`--codec=prores --prores-profile=4444`, o VP9 con `yuva420p`), así que sirve para piezas que van **encima** de otro video en un editor: tercios inferiores, títulos, contadores, llamadas a la acción, marcos de capítulo. La otra vía es hacer la composición completa en Remotion con el video de fondo en `<Video>` de `@remotion/media`.

`/remotion-render` también exporta una línea de tiempo OpenTimelineIO editable, útil para terminar el montaje en un editor tradicional.

## 5.6 Vista previa dentro de una app

`@remotion/player` muestra la composición dentro de cualquier app React, con `inputProps` que cambian en vivo (un formulario a la izquierda, la vista previa a la derecha) y `controls`, `loop` y `autoPlay`. Para un video de varias escenas, conviene un `<Thumbnail>` por escena y un reproductor para la escena activa. El render final va por el servidor (CLI o Node) o, si la composición cabe en sus límites, por `@remotion/web-renderer` en el mismo navegador.

## 5.7 Producción por lotes con un agente

El patrón del caso real para una serie de piezas (una por publicación de un calendario):

1. Por cada pieza, un `video.md` con solo el prompt (escenas en el mini-lenguaje de líneas).
2. El agente construye una pieza por commit, en la carpeta `src/<slug>/`.
3. Revisión de cada una: hojas de contacto 9:16 y 4:5, contraste de cada dato contra su fuente, recorrido de Studio sin errores y LUFS.
4. Solo los datos confirmados entran: las piezas cuyo contenido tenía datos «por confirmar» quedaron sin video.

Resultado: 9 videos nuevos en una sesión, de -15,2 a -12,2 LUFS, uno por commit; la única corrección pedida fue quitar unas barras que sugerían una calidad medida que no existía.

## 5.8 Cuándo no usar Remotion

| Necesitas | Mejor |
| :--- | :--- |
| Metraje realista, personas | Cámara o un generador de video |
| Cortar y montar horas de material | Un editor de video (no lineal) |
| Un clip único y muy artesanal | After Effects o similar |
| Un efecto que es un shader pesado | WebGL con `@remotion/three` o una herramienta de shaders, y medir el render |
