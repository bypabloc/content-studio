# 6. Pruebas de concepto

Ocho pruebas, de menor a mayor. Cada una tiene un objetivo, pasos, criterios de aceptación medibles y, cuando existe, el resultado medido en el caso real.

## PoC 1. Hola Remotion en dos formatos

**Objetivo**: un proyecto con skills, una composición en 9:16 y 4:5 desde un solo lienzo, una portada y un MP4.

```bash
npx create-video@latest --yes --blank mi-video && cd mi-video
npx remotion skills add          # reinicia la sesión del agente después
git init && git add -A && git commit -m "chore: proyecto base"
npx remotion studio
```

Prompt: *«/remotion-create Crea una composición `Hola` de 6 s a 30 fps en 1080x1920 y otra `HolaFeed` en 1080x1350 con el mismo componente y un `Stage` de 1080x1920 escalado. Fondo #0D0E13, título "Hola" en Inter 700 de 128 px que entra subiendo 10 px desde un desenfoque de 6 px en 8 cuadros. Anima solo con useCurrentFrame e interpolate. No renderices.»*

**AC**: las dos composiciones abren en Studio sin error; `npx remotion still … --frame=30` da el título nítido y centrado en las dos; `grep -rE "transition:|@keyframes|animate-|Math.random" src` no encuentra nada.

## PoC 2. Tokens y un componente con `at`/`outAt`

**Objetivo**: separar el estilo del contenido.

Pasos: `tokens.ts` (colores, tipografía, motion), `fonts.ts` con `loadFont` explícito, `Headline`, `Kicker` y `Caption` que solo leen tokens, y una escena que los usa con cuadros locales.

**AC**: cambiar `colors.accent` en un solo lugar cambia todo el video; ningún archivo de escena tiene un hex, una fuente ni un tamaño en px de texto (`grep -E "#[0-9A-Fa-f]{6}|fontSize" src/<video>` vacío).

## PoC 3. Terminal con tipeo y sonido sincronizado

**Objetivo**: la receta 9 de [04-catalogo-de-efectos.md](04-catalogo-de-efectos.md) con un `key.wav` cada 2 caracteres, un `tick` por línea de salida y un `whoosh` 2 cuadros antes del corte.

**AC**: el borrador con audio no tiene más de dos sonidos superpuestos (revisión de la pista en Studio); el cursor sigue parpadeando al final; la línea completa queda quieta ≥ 1 s.

## PoC 4. Imitar una referencia (un componente)

**Objetivo**: el método de [03-imitar-estilos.md](03-imitar-estilos.md) aplicado a un solo elemento de un video que te guste (por ejemplo, el titular con halo o la pastilla con borde).

Pasos: tira de cuadros del tramo, paleta y colores exactos, fuente equivalente por ancho, tiempos y curva, ficha corta, tokens y componente, still lado a lado.

**AC**: ancho del titular ±2 % del original escalado; número de cuadros de la entrada igual al medido; colores con el mismo hex (±2 por canal) en el still. **Resultado real**: Inter 700 a -0,015 em dio 690 px contra 694 px; entrada de 8 cuadros con `out(cubic)`, igual que la medida.

## PoC 5. Un tema completo con catálogo

**Objetivo**: una familia completa (tokens, 10–20 componentes, mapa de sonido, `Stage`, `Catalog.tsx` de ~40 s con textos de relleno).

**AC**: el catálogo muestra cada componente al menos una vez; abre en Studio sin error; su render mide entre -16 y -12 LUFS con pico ≤ -1 dBTP; la especificación de la familia lista cada componente con sus props. **Resultado real**: 8 catálogos de 36–47 s, de -14,1 a -12,3 LUFS; 23 composiciones abiertas en Studio sin error; 62 SFX sintetizados para los 8 temas.

## PoC 6. Video real con el tema

**Objetivo**: un video de 60–80 s pedido con el mini-lenguaje de escenas.

**AC**: cada texto en pantalla coincide carácter por carácter con el guion; cada línea de narración dura ≥ 11 cuadros por palabra; ningún elemento clave sale de la zona segura (sin avisos `SAFE-AREA OVERFLOW`); 9:16 y 4:5 sin recortes; LUFS en rango. **Resultado real**: piloto de 81,5 s con 15 componentes nuevos: ~20 min de trabajo del agente (estimado por las horas de inicio y fin), render de 54 s (9:16) y 50 s (4:5), borrador en 29 s; dos videos posteriores de 71 y 62 s en ~70 min en total, investigación incluida.

## PoC 7. Lote por props desde Node

**Objetivo**: 10 videos de la composición de datos de [05-casos-de-uso.md](05-casos-de-uso.md) §5.3, uno por JSON, con el navegador reutilizado.

**AC**: los 10 MP4 y sus portadas existen; la duración de cada uno coincide con la calculada por `calculateMetadata` (`ffprobe`); el tiempo por video baja frente a lanzar el CLI 10 veces (mídelo).

## PoC 8. Voz, subtítulos y masterización

**Objetivo**: una narración (grabada o sintetizada), su transcripción por palabra, `createTikTokStyleCaptions`, animaciones ancladas a palabras, una base musical y la masterización.

**AC**: el desfase entre palabra dicha y palabra resaltada es ≤ 2 cuadros en 5 puntos medidos; la mezcla mide -14 ±1 LUFS con pico ≤ -1 dBTP sin limitar más de 3 dB; el espectrograma no muestra cortes. **Contraste con el caso real**: sin voz ni música, solo SFX, la mezcla quedó en ~-19 LUFS; con una base sintetizada en loop llegó a -12/-15.

## Medición común

```bash
ffprobe -v error -show_entries format=duration -of csv=p=0 out/v.mp4                           # duración
ffmpeg -i out/v.mp4 -vn -af loudnorm=print_format=summary -f null - 2>&1 | tail -12             # LUFS y pico real
ffmpeg -y -i out/v.mp4 -lavfi showspectrumpic=s=800x300 tmp/spec.png                           # espectrograma
ffmpeg -i out/v.mp4 -vf "fps=1,scale=180:-2,tile=9x6" -frames:v 1 tmp/sheet.jpg                 # hoja de contacto
```
