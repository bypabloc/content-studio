# 3. Imitar un estilo y volverlo componentes

La pregunta de fondo: tienes videos de referencia que te gustan y quieres producir los tuyos con ese lenguaje visual, sin copiar la identidad de nadie. La respuesta que funcionó es tratar el estilo como un **sistema medible** (paleta, tipografía, layout, componentes, tiempos y sonido) y convertir cada medida en un token o en un componente de Remotion.

## 3.1 Cómo se llegó a los temas: la evolución del caso real

| Etapa | Qué se hizo | Lo que enseñó |
| :--- | :--- | :--- |
| 1. Kit de marca | Se tomó la **estructura** de un carrusel de referencia (marca arriba a la izquierda, contador «01 / 08», etiqueta en mayúsculas espaciadas, título grande, cifra enorme en acento, barra de progreso segmentada) con colores y tipografías propios, y se escribió como 16 componentes + `tokens.ts` | Lo que se escribe como componente se reutiliza; lo que queda en el prompt se pierde |
| 2. Estilo «explainer» | Se analizaron 4 videos cuadro por cuadro y se imitaron sus **efectos** (foco que entra y sale, narración palabra por palabra, palabra clave en degradado, ventanas de terminal con órbitas, conteos, sellos) con la paleta propia | Los efectos se pueden separar de la paleta; no hubo ningún corte duro en los 4 videos: todo era animación continua |
| 3. Stock de objetos | Laptop, calendario, documento, base de datos, gráfico y balanza dibujados en SVG dentro de un mundo CSS 3D (`perspective` + `preserve-3d`, sin Three.js), con presets de entrada, reposo y salida | Los objetos con «acciones» con nombre (`lidOpenAt`, `flipAt`, `tiltAt`) se piden desde el prompt sin escribir código |
| 4. Temas 1:1 | 12 videos de referencia se agruparon en **8 familias** y cada familia se replicó como un tema completo: paleta en hex medida, tipografías equivalentes de Google Fonts medidas por ancho, layout en px, tiempos contados cuadro a cuadro y diseño sonoro | La fidelidad sale de medir, no de describir |
| 5. Catálogos | Una composición de 36–47 s por tema que muestra cada componente con textos de relleno | El catálogo es la prueba visual del tema y el menú para el siguiente prompt |
| 6. Producción | 12 videos reales, uno por publicación, cada uno en un tema elegido según el tipo de pieza | Con el tema hecho, un video nuevo es un prompt de escenas |

## 3.2 Qué se copia y qué no

| Se copia (el sistema) | No se copia (la identidad) |
| :--- | :--- |
| Paleta como roles (fondo, acento, texto, estados) | Logos de productos, mascotas, personajes |
| Familia tipográfica equivalente y su escala | Nombre, handle, foto o marca de agua del creador |
| Layout: zonas, márgenes, posiciones | Tarjeta final con su marca o su URL |
| Componentes genéricos (terminal, pastilla, dial, contador) | Ilustraciones, fotos de stock, capturas de terceros |
| Tiempos y curvas de animación | El audio de la referencia (voz, música, efectos) |
| Carácter del diseño sonoro | Textos y guiones |

El estilo como tal (colores, ritmos, tipos de componente) en general no se protege; la presentación que identifica a alguien sí puede generar confusión. La regla práctica: si un espectador podría creer que el video es **del creador de la referencia**, sobra algo. La firma va en un espacio neutro con tu nombre. Esto no es asesoría legal.

## 3.3 Paso 1: inventario y cuadros

```bash
ffprobe -v error -show_entries stream=width,height,r_frame_rate,codec_name -of csv=p=0 ref.mp4
ffmpeg -i ref.mp4 -vf fps=2 frames/frame-%04d.jpg                         # 2 cps alcanza para estudiar; frame-0001 = segundo 0
ffmpeg -i ref.mp4 -vf "fps=1,scale=180:-2,tile=9x6" -frames:v 1 sheet.jpg   # hoja de contacto del video completo
ffmpeg -i ref.mp4 -vf "select='gt(scene,0.3)',showinfo" -f null - 2>&1 | grep pts_time   # cortes duros
ffmpeg -i ref.mp4 -af silencedetect=n=-40dB:d=0.25 -f null - 2>&1 | grep silence        # ¿hay voz o música continua?
```

Para estudiar **un** efecto, saca todos los cuadros de un tramo y únelos en una tira con el número de cuadro impreso:

```bash
#!/usr/bin/env bash
# clip.sh video.mp4 INICIO_S DURACION_S CARPETA [COLUMNAS]
set -euo pipefail
in="$1"; ss="$2"; dur="$3"; out="$4"; cols="${5:-6}"
mkdir -p "$out"
ffmpeg -y -loglevel error -ss "$ss" -t "$dur" -i "$in" -vf fps=30 "$out/f-%03d.png"
n=$(ls "$out"/f-*.png | wc -l); rows=$(( (n + cols - 1) / cols ))
ffmpeg -y -loglevel error -ss "$ss" -t "$dur" -i "$in" \
  -vf "fps=30,scale=240:-1,drawtext=text='%{n}':x=6:y=6:fontsize=20:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=${cols}x${rows}" \
  -frames:v 1 "$out/sheet.jpg"
```

## 3.4 Paso 2: medir

### Color

Dos herramientas: k-means para la paleta dominante y un selector de color en coordenadas exactas (mediana de 3×3 píxeles, para no caer en un borde con antialiasing).

```python
# palette.py: colores dominantes de una o más imágenes. python -I palette.py [-k 8] img1.jpg ...
import sys
import numpy as np
from PIL import Image

def kmeans(px, k, iters=20, seed=1):
    rng = np.random.default_rng(seed)
    c = px[rng.choice(len(px), k, replace=False)].astype(float)
    for _ in range(iters):
        lab = ((px[:, None, :] - c[None]) ** 2).sum(-1).argmin(1)
        for i in range(k):
            if (m := px[lab == i]).size:
                c[i] = m.mean(0)
    return c, np.bincount(lab, minlength=k) / len(px)

args = sys.argv[1:]
k = int(args[1]) if args[:1] == ['-k'] else 8
paths = args[2:] if args[:1] == ['-k'] else args
px = np.concatenate([np.asarray(Image.open(p).convert('RGB').resize((144, 256))).reshape(-1, 3) for p in paths]).astype(float)
c, share = kmeans(px, k)
for i in np.argsort(-share):
    print('#%02X%02X%02X  %5.1f%%' % (*(int(round(v)) for v in c[i]), share[i] * 100))
```

```python
# pick.py: color exacto en puntos. python -I pick.py img.jpg 200,798 86,900
import sys
import numpy as np
from PIL import Image

im = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(int)
for pt in sys.argv[2:]:
    x, y = map(int, pt.split(','))
    r, g, b = np.median(im[max(0, y - 1):y + 2, max(0, x - 1):x + 2].reshape(-1, 3), 0).astype(int)
    print(f'{x},{y}  #{r:02X}{g:02X}{b:02X}')
```

Cada color se registra por **rol** (fondo, acento, texto, secundario, atenuado, divisor, OK, error, tachado), con dónde aparece y cómo se midió. Los degradados se miden en franjas (8 muestras a lo largo de la palabra); los brillos, junto al glifo. Lo que no se pudo medir se marca `[estimado]`.

### Tipografía

Las fuentes comerciales de la referencia se reemplazan por la equivalente libre más cercana, **elegida por medida**:

1. Mide en un cuadro el ancho y la altura de mayúscula de una palabra conocida (p. ej. 694 px de ancho en el lienzo escalado).
2. Renderiza la misma palabra con cada candidata de Google Fonts en el mismo tamaño y compara con `measureText`.
3. Ajusta el interletrado hasta que coincida. Caso real: Inter 700 a -0,015 em dio 690 px contra 694 px (1 % de error) y la misma altura de mayúscula; un avance mono de 0,6 em delató JetBrains Mono.

Se registra rol, aspecto, fuente, peso, tamaño a 1080 px, interletrado y caja (mayúsculas u oración).

### Layout

Mide las cajas en píxeles del original y escálalas al lienzo de diseño (720×1280 → 1080×1920 es ×1,5). Registra lo que se repite: centro del titular, margen lateral, posición de la narración, de la fila de chips, tamaño de cada ventana y radio de cada esquina.

### Tiempo y curva

Con la tira de cuadros de §3.3, cuenta cuántos cuadros tarda cada animación desde el primer cambio hasta que se asienta, y anota la posición en cada cuadro. Tres o cuatro puntos bastan para reconocer la curva:

| Patrón medido | Curva |
| :--- | :--- |
| Avanza mucho al principio y frena | `Easing.out(Easing.cubic)` o `out(quad)` |
| Arranca lento y acelera hasta salir | `Easing.in(Easing.cubic)`; p. ej. un empuje medido como x = 800·(t/14)³ |
| Se pasa y vuelve | `spring` con rebote (`damping` 10–12) |
| Se pasa una vez muy rápido | `Easing.bezier(0.7, 0, 0.25, 1)` (latigazo) |
| Velocidad constante | `Easing.linear` (tipeo, giro de trazos) |

El tipeo se mide en caracteres por cuadro (1,2 para un prompt, 1,6 para un comando, 0,5 para una URL tipeada «a mano»).

### Sonido

Si la referencia tiene voz encima, la relación sonido–animación solo se puede estimar. Un mapa de eventos ayuda: detección de ataques por flujo espectral y una clasificación por duración, centroide y planitud.

```python
# Fragmento central de audio_events.py (numpy, ffmpeg en el PATH)
x = load_mono(path, sr=22050)                     # ffmpeg -ac 1 -ar 22050 -f f32le -
frames = x[idx] * np.hanning(1024)                # ventanas de 1024 con salto de 256
spec = np.abs(np.fft.rfft(frames, axis=1))
flux = np.maximum(0, np.diff(np.log1p(spec * 10), axis=0)).sum(1)   # ataques
thr = np.convolve(flux, np.ones(43) / 43, mode='same') * 1.6 + np.percentile(flux, 60)
# por evento: duración, pico dBFS, centroide, energía grave/aguda, planitud y pendiente del centroide
if low > 0.5 and dur > 0.15:      cls = 'impact'
elif rise > 0.25 and slope > 1500: cls = 'riser'
elif dur > 0.18 and flat > 0.08:  cls = 'whoosh'
elif dur < 0.09 and cen > 2500:   cls = 'click'
else:                             cls = 'pop' if dur < 0.2 else 'tonal'
```

Resultado de un caso: clics agudos de 15–50 ms (centroide 4–7 kHz) en cada elemento que aparece (~60 en 108 s), un whoosh grave de 460 ms (~550 Hz) en cada salida de escena y una base grave casi inaudible (55/110/220 Hz a ~-32 dBFS, pulso de 1 s).

## 3.5 Paso 3: ficha por video y familias

Una ficha por video de referencia, siempre con las mismas secciones:

```text
# <video>: ficha de estilo
Familia · duración · formato · fecha
## Resumen            qué lo hace reconocible, en 3–4 frases
## Paleta             rol | hex | dónde aparece | cómo se midió
## Tipografía         rol | aspecto | Google Fonts | peso | tamaño a 1080 | interletrado | caja
## Layout (1080x1920) posiciones fijas en px
## Items              item | descripción | estados | segundos | componente del tema
## Animaciones        efecto | elemento | cuadros | curva | retardo | medido en
## Transiciones       cómo se pasa de una escena a otra
## Escenas            tramo (s) | qué pasa
## Diseño sonoro      tipo de animación | sonido | veces
## Lo que no se copia
```

Después se agrupan los videos que comparten sistema. En el caso real, 12 videos dieron 8 familias; tres que solo variaban en contenido quedaron en una:

| Familia (nombre propio) | Qué la hace reconocible | Tipografías libres | Sirve para |
| :--- | :--- | :--- | :--- |
| violet-night | Noche violeta, celulares con chat, tarjetas, íconos de línea, contadores grandes, narración abajo | Inter Tight | Historia de producto |
| ember-terminal | Negro con estrellas, terminales con borde naranja, órbitas punteadas, titular blanco con halo, texto mono | Inter + JetBrains Mono | Explicación técnica de terminal |
| signal-orange | Negro con bokeh, crema y fondos naranja enteros; títulos anchos en mayúsculas, «01 · GRATIS», lista final | Archivo Black + Anton + JetBrains Mono | Lista de herramientas |
| countdown-terminal | Carbón con brillo, cabecera con cuenta regresiva, barra de pasos, final en verde | Barlow Condensed + JetBrains Mono + Inter | Tutorial por pasos con tiempo |
| warm-poster | Póster ilustrado, tarjetas crema, condensada con palabra dorada, sellos | Fira Sans Condensed + Fira Mono | Anuncio llamativo |
| pastel-ui | Degradado pastel, maquetas blancas, serif itálica de acento, contador de checklist | Archivo + Newsreader + Figtree + DM Mono | Checklist |
| forest-ledger | Verde profundo, panel de app y libro de cuentas con la cifra que baja como odómetro | Archivo + Fraunces + Space Mono | Ahorro o costo que baja |
| green-stage | Escenario oscuro con foco verde, íconos de vidrio, pestañas de sección, palabras enmarcadas | Plus Jakarta Sans + DM Mono | Comparación de opciones |

Luego, una **especificación por familia**: tokens, componentes con sus props, tabla de movimiento, mapa de sonido, reglas de layout y un ejemplo de cómo pedir un video con ese tema.

## 3.6 Paso 4: el tema en código

```text
themes/<tema>/
├── tokens.ts     # canvas, colors, fonts, type, radii, strokes, glows, layout, motion (cada número con su medición en un comentario)
├── fonts.ts      # use<Tema>Fonts(): loadFont con pesos y latin, espera antes de medir
├── motion.ts     # progress, fadeInOut, slideOutTransform, typedCount, cursorOn
├── Stage.tsx     # lienzo 1080x1920 escalado + fondo a sangre
├── <Componente>.tsx …   # Headline, Kicker, Caption, Pill, TerminalWindow, Stat, Dial, SceneSlide, SignatureCard
├── sound.ts      # mapa animación → archivo y volumen + <Tema>Sfx + base en loop
├── Catalog.tsx   # demo de 36–47 s con textos de relleno (no se publica)
└── index.ts
```

`tokens.ts` es la ficha hecha código:

```ts
export const colors = {
  bg: '#000000',            // pick: esquinas, todos los cuadros
  accent: '#D97757',        // bordes de ventana, pastillas (pick #DA7757)
  headline: '#ECECEC',      // relleno del titular
  dim: '#888888',           // kicker y líneas secundarias
  ok: '#52B66B', error: '#EE7A97', strike: '#FF464B',
} as const;

export const type = {
  heroTitle: {size: 128, weight: 700, tracking: '-0.015em'},  // altura de mayúscula 64 en el original
  kicker: {size: 29, weight: 400, tracking: '0.03em'},
  caption: {size: 30, weight: 400, tracking: '0.025em'},
} as const;

export const motion = {
  titleIn: {dur: 8, rise: 10, blur: 6, easing: Easing.out(Easing.cubic)},  // cuadros 123–131 de la tira
  slideOut: {dur: 14, distance: 1200, scaleTo: 0.96, easing: Easing.in(Easing.cubic)},
  sceneGap: 5,               // cuadros de negro entre escenas
  typeCharsPerFrame: 1.2,
} as const;
```

Los componentes leen solo tokens y reciben `at`/`outAt` en cuadros locales:

```tsx
const progress = (f: number, at: number, dur: number, easing = Easing.linear) =>
  interpolate(f, [at, at + Math.max(1, dur)], [0, 1], {easing, extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

export const Headline: React.FC<{text: string; at?: number; y?: number; size?: 'hero' | 'title'}> = ({text, at = 0, y = layout.titleY, size = 'title'}) => {
  const f = useCurrentFrame();
  const spec = size === 'hero' ? type.heroTitle : type.title;
  const t = progress(f, at, motion.titleIn.dur, motion.titleIn.easing);
  return (
    <div style={{position: 'absolute', left: 0, width: canvas.width, top: y - spec.size * 0.6, textAlign: 'center',
      fontFamily: fonts.headline, fontWeight: spec.weight, fontSize: spec.size, letterSpacing: spec.tracking,
      whiteSpace: 'nowrap', color: colors.headline, textShadow: glows.headline, opacity: t,
      transform: `translateY(${(1 - t) * motion.titleIn.rise}px)`, filter: t < 1 ? `blur(${(1 - t) * motion.titleIn.blur}px)` : undefined}}>
      {text}
    </div>
  );
};
```

Reglas que mantuvieron los temas consistentes:

* Un video usa **un** tema. Si falta algo, se agrega **al tema** antes de usarlo en una escena; nunca un color o tamaño suelto en la escena.
* El acento se reserva: en un tema de terminal, el naranja es el único acento, el rojo solo tacha y el verde solo marca OK.
* Las medidas por defecto son las medidas; las adaptaciones (p. ej. narración en lugar de voz, con ≥ 11 cuadros por palabra) se anotan.
* El mapa de sonido vive en el tema: el video dice «`pop` en el cuadro 40», no qué archivo ni qué volumen.

## 3.7 Paso 5: sonidos propios

Los sonidos que la biblioteca no tenía se **sintetizaron** con numpy, deterministas (semilla fija) y descritos por lo que se midió en la referencia. En el caso real fueron 62 efectos para 8 temas, sin derechos de terceros.

```python
SR = 44100
RNG = np.random.default_rng(20261124)

def tick():   # 30 ms, ruido de banda 3–8 kHz + ping de 2,6 kHz, caída rápida
    t = np.arange(int(SR * 0.03)) / SR
    x = bandpass(RNG.standard_normal(len(t)), 3000, 8000) * np.exp(-t / 0.006)
    return x + 0.5 * np.sin(2 * np.pi * 2600 * t) * np.exp(-t / 0.004)

def whoosh():  # 460 ms, ruido 250 → 1200 Hz que crece y cae
    sec = 0.46; t = np.arange(int(SR * sec)) / SR; n = RNG.standard_normal(len(t))
    mix = t / sec
    env = np.where(t < 0.3, (t / 0.3) ** 2, np.exp(-(t - 0.3) / 0.05))
    return ((1 - mix) * bandpass(n, 200, 700) + mix * bandpass(n, 600, 1800)) * env

def bed():     # base de 16 s que cierra el loop: 55/110/220 Hz con pulso de 1 s
    t = np.arange(int(SR * 16)) / SR
    x = np.sin(2*np.pi*55*t) + 0.7*np.sin(2*np.pi*110*t) + 0.25*np.sin(2*np.pi*220*t)
    return x * (0.75 + 0.25 * np.cos(2 * np.pi * t))
```

`bandpass` es la resta de dos pasabajos de un polo. Cada archivo se normaliza a -3 dBFS (la base a -6), se escribe en WAV de 16 bits y se registra en `LICENSES.csv` como obra propia.

## 3.8 Paso 6: verificar la réplica

| Prueba | Cómo | Criterio |
| :--- | :--- | :--- |
| Lado a lado | Still del catálogo y cuadro de la referencia en el mismo tamaño | Colores, posiciones y escala coinciden a simple vista |
| Ancho de titular | `measureText` contra la medida | ±1–2 % |
| Tiempos | Tira de cuadros del catálogo contra la del original | Mismo número de cuadros por animación |
| Studio | Abrir el catálogo con un navegador automatizado | Carga y se reproduce sin error |
| Sonido | LUFS y pico del catálogo renderizado | Dentro del rango objetivo |

## 3.9 Paso 7: pedir un video en el tema

Con el tema hecho, el prompt nombra componentes, props y cuadros (ver [02-hacer-videos.md](02-hacer-videos.md) §2.5). Para elegir el tema, el **tipo de pieza** decide (tabla de §3.5): una lista va en un tema de lista, un tutorial en uno de pasos, una comparación en uno de opciones. Lo que el prompt no nombra lo decide el agente y lo reporta.
