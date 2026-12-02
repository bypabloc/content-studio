# 2. Cómo se hace un video con Remotion y un agente

Este es el flujo que funcionó en un caso real: un proyecto de marca personal que produjo una docena de videos de 50 a 80 s (9:16 para Reels y 4:5 para LinkedIn), con efectos y sonido, sin voz, todos con un agente de código. Los tiempos medidos están en [06-pruebas-de-concepto.md](06-pruebas-de-concepto.md).

## 2.1 Las tres capas del estilo

El error más común es meter el estilo en el prompt. En el caso real se separó así:

| Capa | Qué contiene | Dónde vive | Por qué |
| :--- | :--- | :--- | :--- |
| **Tokens** | Colores en hex, fuentes, tamaños, radios, trazos, brillos, zonas del layout y tiempos de animación | `tokens.ts` del tema | El agente copia valores exactos de un texto mucho mejor que de una imagen |
| **Componentes** | `Headline`, `Caption`, `TerminalWindow`, `Pill`, `Stat`… con props `at`/`outAt` | Carpeta del tema | El estilo deja de depender de la memoria del modelo: si un componente existe, se usa |
| **Reglas** | «Nunca colores sueltos en una escena», «solo los sonidos registrados», tiempo de lectura, zonas seguras | Un `AGENTS.md` corto (menos de 200 líneas) en el proyecto de video | Son contexto, no configuración forzada: cuanto más concretas, más se cumplen |

Las imágenes de referencia sirven para fijar jerarquía y proporciones la primera vez; después, lo que manda son los tokens y los componentes.

## 2.2 Estructura del proyecto

```text
video/
├── AGENTS.md                       # reglas duras (CLAUDE.md solo lo importa)
├── remotion.config.ts              # jpeg, sobrescribir, premontaje, renderer angle para efectos
├── public/sfx/                     # sonidos permitidos + LICENSES.csv (archivo, autor, licencia, URL, fecha)
├── scripts/                        # análisis de referencias, síntesis de SFX, masterización
└── src/
    ├── Root.tsx                    # registra composiciones en <Folder>
    ├── brand/themes/<tema>/        # tokens, fuentes, Stage, componentes, sonido y Catalog
    ├── review/ReviewSheet.tsx      # hoja de contacto de stills para revisar
    └── <video-slug>/               # timeline.ts, scenes.tsx, SoundMap.tsx, <Video>.tsx
```

Una composición por formato, el mismo componente:

```tsx
<Folder name="mi-video">
  <Composition id="MiVideoVertical" component={MiVideo} width={1080} height={1920} fps={30} durationInFrames={TOTAL} schema={schema} defaultProps={{withSound: true}} />
  <Composition id="MiVideoFeed" component={MiVideo} width={1080} height={1350} fps={30} durationInFrames={TOTAL} schema={schema} defaultProps={{withSound: true}} />
</Folder>
```

## 2.3 El lienzo de diseño que se escala

Se diseña **una vez** en un lienzo fijo (1080×1920) y un `Stage` lo escala al formato de salida. El fondo va a sangre; el contenido, centrado. Así el 4:5 sale sin rediseñar:

```tsx
export const Stage: React.FC<{children: React.ReactNode}> = ({children}) => {
  const {width, height} = useVideoConfig();
  const s = Math.min(width / 1080, height / 1920);
  return (
    <AbsoluteFill style={{backgroundColor: colors.bg, overflow: 'hidden'}}>
      <Background width={width} height={height} />
      <div style={{position: 'absolute', left: (width - 1080 * s) / 2, top: (height - 1920 * s) / 2,
        width: 1080, height: 1920, transform: `scale(${s})`, transformOrigin: '0 0'}}>
        {children}
      </div>
    </AbsoluteFill>
  );
};
```

Variante usada en un estilo más compacto: un lienzo de 785×980 escalado a la zona segura (escala 1 en 9:16, ~1,17 en 4:5).

## 2.4 Zonas seguras y legibilidad

| Regla | Valor | Fuente |
| :--- | :--- | :--- |
| Zona segura de Reels en 1080×1920 | ~270 px arriba, ~670 px abajo, ~230 px a la derecha, ~65 px a la izquierda | Guías de la comunidad atribuidas a Meta, sin documento oficial. Remotion publica un overlay de zonas seguras para revisar |
| 4:5 en LinkedIn | Sin fuente oficial; se usan los márgenes de las skills (80 px a los lados, 100 px arriba y abajo) | Criterio |
| Tiempo de lectura | ≥ 0,35 s por palabra (≈ 11 cuadros a 30 fps) y ≥ 1 s por línea; una línea de 6 palabras ≈ 2,5 s | Guías de subtítulos (BBC, UE) |
| Destellos | No más de 3 por segundo | WCAG 2.2, criterio 2.3.1 |
| Sonido apagado | En celular, solo una parte del público ve con sonido: el texto en pantalla cuenta la historia completa y el audio refuerza | LinkedIn (2017; verificar vigencia) |
| Texto quieto | Lo que se lee no se mueve; el movimiento va en las entradas, las salidas y los cortes | Criterio |

Un componente `SafeArea` que, al renderizar, avisa en la consola (`SAFE-AREA OVERFLOW`) si un elemento clave sale de la zona evita revisar a ojo cada cuadro.

## 2.5 El prompt de un video

Remotion no publica una guía de prompts; publica skills y una galería comunitaria. Lo que funcionó:

1. **Alcance**: carpeta donde trabaja el agente y qué no toca («respeta mis cambios manuales»).
2. **Qué leer antes**: las reglas del proyecto, la carpeta del tema y su especificación, y las skills.
3. **Meta**: duración, formatos, tema, de qué trata.
4. **Reglas**: texto en pantalla literal (carácter por carácter), cada dato sale de una fuente nombrada y no se agrega ninguno, solo componentes del tema, solo sonidos registrados, como máximo dos a la vez.
5. **Escenas** con cuadros locales, en un mini-lenguaje de líneas:

```text
ESCENA 1 Gancho (200 f) · SceneSlide out 181 left
COMP Kicker "patrón de ingeniería" at 4 ; Headline "Tests en paralelo" hero accent at 10
COMP TerminalWindow small "zsh" at 20 · OrbitRings cx 540 cy 909 at 26 part back+front
COMP Pill "secuencial por defecto" filled · y 1405 · at 150
CAPTION "Corría 1.200 tests en serie." at 24 out 108 ; "Tardaba 14 minutos." at 116
SFX tick 4 · thump 10 · riser 20 · pop 150 · whoosh 181
```

6. **Revisión**: borrador, hoja de contacto, stills, revisión en Studio, render final, masterización y reporte de LUFS y pico.

Las instrucciones técnicas en inglés y el texto en pantalla en español escrito literal dieron el mejor resultado: con prompts de código en otro idioma, el modelo mezcla idiomas en los comentarios.

Para iterar sirven frases cortas y absolutas: «hay un salto en 4,2 s», «la escena 3 va rápido: sostén cada línea 0,5 s más», «sube el titular 20 px».

## 2.6 Revisión por etapas (barata primero)

| Etapa | Comando | Qué buscas |
| :--- | :--- | :--- |
| 1. Borrador | `npx remotion render <id> tmp/draft.mp4 --scale=0.4 --muted` | Ritmo y orden; 81 s de video renderizan en ~29 s |
| 2. Hoja de contacto | `ffmpeg -i tmp/draft.mp4 -vf "fps=1,scale=180:-2,tile=9x6" -frames:v 1 tmp/sheet.jpg` | Un vistazo a todo el video en una imagen |
| 3. Stills | `npx remotion still <id> tmp/s3.png --frame=412` en cada formato | Tipografía, cortes de línea, zonas seguras, a tamaño real |
| 4. Studio | Abrir cada composición con un navegador automatizado y comprobar que carga y se reproduce | Errores que `tsc` y el render no muestran |
| 5. Render final | `npx remotion render <id> out/raw.mp4 --codec=h264 --crf=18` | — |
| 6. Audio | Masterización (§2.8) y medición | -16 a -12 LUFS, pico ≤ -1 dBTP |
| 7. Portada | `npx remotion still <id> out/cover.png --frame=<n>` | Un cuadro elegido **antes** del render: todo visible y quieto |

Revisa con stills, no con renders completos, hasta la pasada final. Una composición `ReviewSheet` que reciba una lista de PNG y los ordene en cuadrícula sirve para comparar 9:16 y 4:5 lado a lado.

## 2.7 Sonido

| Fuente | Licencia | Uso |
| :--- | :--- | :--- |
| Síntesis propia (Python + numpy, semilla fija) | Obra propia | La opción sin riesgo; ver [03-imitar-estilos.md](03-imitar-estilos.md) §3.7 |
| Kenney (Interface, Impact) | CC0 | SFX sin atribución |
| Freesound filtrado a CC0 | CC0 (CC-BY exige crédito; CC-BY-NC prohíbe uso comercial) | Revisar cada clip |
| Seis SFX de `@remotion/sfx` (whoosh, whip, page-turn, switch, mouse-click, shutter) | CC0 según su página | Sí |
| Sonidos «meme» (vine-boom, bruh…) | Sin licencia declarada | No |
| Pixabay, YouTube Audio Library, Uppbeat gratis, Meta Sound Collection | Restricciones (Content ID, solo su plataforma, crédito obligatorio) | Evitar para música |

Música de fondo gratuita, sin atribución y segura en todas las redes a la vez: **no se encontró** una fuente confiable. Alternativas: música generada localmente con un modelo de licencia comercial, pistas CC0 revisadas una por una o una base sintetizada (un pulso grave en loop).

Cada archivo se registra en un `LICENSES.csv` con archivo, autor, licencia, URL y fecha. Reglas de mezcla que funcionaron: volumen 0,3–0,8 por SFX, nunca más de dos a la vez, el whoosh 2 cuadros **antes** del corte para que el pico caiga en la aceleración.

```tsx
<Audio src={staticFile('sfx/bed.wav')} loop
  volume={(f) => 0.22 * Math.min(1, f / 15, Math.max(0, (durationInFrames - f) / 30))} />
```

## 2.8 Sonoridad: el problema de los SFX solos

Una mezcla de solo SFX cortos midió **-26 a -29 LUFS** con picos de -5 dBTP: los transitorios son breves y espaciados. Con ganancia + limitador de pico real (+16 dB) llegó a ~-19 LUFS sin deformar los clics; más fuerte, los aplastaba. Con una **base continua** (un pulso grave en loop a 0,22 de volumen) la misma cadena dio **-12,1 a -15,2 LUFS** con 12–15 dB de ganancia. Conclusión: para llegar al rango de redes hace falta una base continua (música o voz).

```bash
# El FFmpeg que trae Remotion no tiene limitador: usa uno completo.
ffmpeg -y -i raw.mp4 -c:v copy -af "volume=13dB,alimiter=limit=0.68:attack=1:release=50:level=false" -ar 48000 -c:a aac -b:a 256k final.mp4
ffmpeg -i final.mp4 -vn -af loudnorm=print_format=summary -f null -     # LUFS integrado y pico real
```

## 2.9 Nivel de efectos

Ningún estudio encontrado mide que más efectos den más alcance. Lo medible es legibilidad. El criterio que se adoptó:

| Recurso | Dónde |
| :--- | :--- |
| Transición con movimiento (slide, wipe, push) + whoosh | Todos los cortes, 6–14 cuadros |
| Motion blur | Solo en la transición, solo al renderizar |
| Light leak | 1–2 cortes secos, nunca sobre texto que se lee |
| Partículas o bokeh con semilla, opacidad ≤ 0,35 | Fondo del gancho y del cierre |
| Count-up con brillo al llegar | Escenas con cifras |
| Zoom lento del fondo (≤ 5 %) | Todo el video |
| Shake, glitch, destellos | No (como mucho un glitch de 4–6 cuadros) |
| Desenfoque (`filter: blur`) | Es lo más caro de renderizar: ≤ 3 elementos desenfocándose a la vez |

## 2.10 Formatos de salida

| Destino | Video | Portada |
| :--- | :--- | :--- |
| Reels / TikTok | 1080×1920, 30 fps, H.264 + AAC | 1080×1920; el feed la recorta a 4:5 y la grilla a 1:1 |
| Feed 4:5 (Instagram, LinkedIn) | 1080×1350 | Misma proporción, JPG o PNG < 2 MB |
| LinkedIn vertical | 9:16 entra al carril vertical | Si no subes portada, LinkedIn elige un cuadro cualquiera |

Un mismo diseño puede dar tres piezas: el MP4, un PDF de slides (stills de cada escena) y la portada.
