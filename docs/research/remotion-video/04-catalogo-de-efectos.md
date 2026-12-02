# 4. Catálogo de efectos y cómo se hacen

Todo lo de esta tabla se hizo con DOM, SVG y CSS animados desde el cuadro: no hizo falta After Effects ni WebGL. Las recetas suponen `const f = useCurrentFrame()`, `const {fps} = useVideoConfig()` y el helper `progress` de [03-imitar-estilos.md](03-imitar-estilos.md) §3.6.

| # | Efecto | Técnica | Cuadros típicos (30 fps) |
| :--- | :--- | :--- | :--- |
| 1 | Fondo oscuro con brillo que se mueve + viñeta | Dos `radial-gradient` cuya posición sigue `Math.sin(f / 90)` | Continuo |
| 2 | Texto que entra desenfocado, sube y se enfoca | `opacity`, `translateY` y `filter: blur` | 8 |
| 3 | Palabras que entran una por una | Lo mismo por palabra, con retraso por índice | 3–4 de escalonado |
| 4 | Palabra clave en degradado, letra por letra | `interpolateColors` por letra + `text-shadow` | 1 por letra |
| 5 | «Cámara» que cambia el foco | Envoltorio con `blur` 18 → 0 → 18 y `scale` 0,94 → 1 → 1,06 | 12 entrada / 12 salida |
| 6 | Escenas solapadas sin corte | `<Sequence>` que se pisan 15 cuadros | 15 |
| 7 | Empuje de escena fuera de cuadro | `translate` con `Easing.in(Easing.cubic)` + 5 cuadros de negro | 14 + 5 |
| 8 | Latigazo (whip) entre escenas | Presentación propia de `TransitionSeries` con desenfoque en el eje | 6 |
| 9 | Tipeo con cursor | `text.slice(0, n)` según el cuadro + bloque que parpadea | 1,2 caracteres/cuadro |
| 10 | Anillos punteados en órbita | SVG `<ellipse>` con `strokeDasharray` y `strokeDashoffset` que avanza; mitad de atrás antes de la ventana, mitad de adelante después | 18 de dibujo |
| 11 | Ícono de línea que se dibuja | `evolvePath` de `@remotion/paths` | 15–24 |
| 12 | Brillo neón | `box-shadow`, `text-shadow`, `drop-shadow` (en DOM); `@remotion/effects` solo en componentes canvas | — |
| 13 | Conteo de cifras | `Math.round(interpolate(...))` + brillo que crece al final | 20–40 |
| 14 | Odómetro (cifra que baja) | Columna de dígitos que se traslada por dígito | 30 |
| 15 | Tachado | Línea absoluta cuyo ancho se interpola; el texto baja al 45 % | 5 + 8 |
| 16 | Sello que golpea | `spring` de escala 2,4 → 1 con rebote y rotación fija | ~10 |
| 17 | Etiqueta que cuelga como péndulo | `rotate = A·e^(−kt)·cos(2πft)` con `transformOrigin` arriba | 30–60 |
| 18 | Interruptor | `spring` en la perilla + `interpolateColors` en el riel | 8 |
| 19 | Cuadrícula que se filtra (500 → 201) | Cientos de `div` con aparición escalonada por `random(seed)`; el resto se apaga | 30–60 |
| 20 | Anillo de porcentaje | `<circle>` con `strokeDasharray = 2πr` | 30 |
| 21 | Objetos 2.5D | Caras SVG en un mundo CSS 3D (`perspective` + `preserve-3d`) | — |
| 22 | Light leak sobre un corte | `lightLeak()` de `@remotion/effects` en un `<Solid>` dentro de `TransitionSeries.Overlay` | 20–30 |
| 23 | Motion blur en transiciones | Prop `motionBlur` de la transición (más eficiente que `<HtmlInCanvasMotionBlur>`) | — |
| 24 | Bokeh o estrellas | Puntos con posición y titileo de `random('seed-i')`, deriva lenta | Continuo |

## 4.1 Recetas

**Foco que entra y sale** (5): todo lo que entra se enfoca y todo lo que sale se desenfoca. Es lo que da sensación de cámara continua.

```tsx
export const Focus: React.FC<{at: number; outAt?: number; children: React.ReactNode}> = ({at, outAt, children}) => {
  const f = useCurrentFrame();
  const i = progress(f, at, 12, Easing.out(Easing.cubic));
  const o = outAt === undefined ? 0 : progress(f, outAt, 12, Easing.in(Easing.cubic));
  const blur = (1 - i) * 18 + o * 18;
  return (
    <div style={{opacity: i * (1 - o), transform: `scale(${0.94 + 0.06 * i + 0.06 * o})`, filter: blur > 0.05 ? `blur(${blur}px)` : undefined}}>
      {children}
    </div>
  );
};
```

**Kinetic con palabra en degradado** (3 y 4): `_palabra_` en el texto marca la clave.

```tsx
export const Kinetic: React.FC<{text: string; at: number; stagger?: number}> = ({text, at, stagger = 3}) => {
  const f = useCurrentFrame();
  return (
    <span>
      {text.split(' ').map((w, i) => {
        const t = progress(f, at + i * stagger, 8, Easing.out(Easing.cubic));
        const key = /^_.*_$/.test(w);
        const word = key ? w.slice(1, -1) : w;
        return (
          <span key={i} style={{display: 'inline-block', marginRight: '0.25em', opacity: t, transform: `translateY(${(1 - t) * 14}px)`, filter: `blur(${(1 - t) * 8}px)`}}>
            {key
              ? [...word].map((ch, j) => {
                  const c = progress(f, at + i * stagger + 6 + j, 6);
                  return <span key={j} style={{color: interpolateColors(c, [0, 1], ['#9CA0A9', colors.accent]), textShadow: c > 0.9 ? glows.accentText : undefined}}>{ch}</span>;
                })
              : word}
          </span>
        );
      })}
    </span>
  );
};
```

**Tipeo con cursor y sonido sincronizado** (9): el mismo cálculo da el texto visible y los cuadros de cada tecla.

```tsx
const typed = (f: number, at: number, len: number, cpf: number) => Math.max(0, Math.min(len, Math.floor((f - at) * cpf)));
const keyFrames = (at: number, len: number, cpf: number, every = 2) =>
  Array.from({length: Math.ceil(len / every)}, (_, k) => at + Math.floor((k * every) / cpf));

export const TypeLine: React.FC<{text: string; at: number; cpf?: number}> = ({text, at, cpf = 1.2}) => {
  const f = useCurrentFrame();
  const n = typed(f, at, text.length, cpf);
  const end = at + Math.ceil(text.length / cpf);
  const cursor = f < end + 4 || Math.floor((f - end) / 16) % 2 === 0;
  return (
    <>
      <span>{text.slice(0, n)}</span>
      <span style={{opacity: cursor ? 1 : 0, background: colors.text, width: '0.6em', display: 'inline-block'}}>&nbsp;</span>
      {keyFrames(at, text.length, cpf).map((k) => <Sfx key={k} kind="key" at={k} />)}
    </>
  );
};
```

**Empuje de escena** (7): la escena entera sale acelerando y deja unos cuadros de negro.

```tsx
export const SceneSlide: React.FC<{outAt?: number; direction?: 'left' | 'right' | 'up'; children: React.ReactNode}> = ({outAt, direction = 'left', children}) => {
  const f = useCurrentFrame();
  const t = outAt === undefined ? 0 : progress(f, outAt, 14, Easing.in(Easing.cubic));
  const d = 1200 * t;
  const dx = direction === 'left' ? -d : direction === 'right' ? d : 0;
  const dy = direction === 'up' ? -d : 0;
  return <AbsoluteFill style={{transform: `translate(${dx}px, ${dy}px) scale(${1 - 0.04 * t})`}}>{children}</AbsoluteFill>;
};
// timeline.ts: cada escena dura su contenido + 14 de salida + 5 de negro
export const DURATIONS = [200, 280, 250, 320] as const;
export const STARTS = DURATIONS.map((_, i) => DURATIONS.slice(0, i).reduce((a, b) => a + b, 0));
export const outOf = (i: number) => DURATIONS[i] - 19;
```

**Ícono que se dibuja** (11):

```tsx
import {evolvePath} from '@remotion/paths';
const d = 'M12 2 L20 6 V12 C20 17 16 21 12 22 C8 21 4 17 4 12 V6 Z'; // escudo
const {strokeDasharray, strokeDashoffset} = evolvePath(progress(f, at, 20, Easing.out(Easing.quad)), d);
<path d={d} fill="none" stroke={colors.accent} strokeWidth={1.5} strokeDasharray={strokeDasharray} strokeDashoffset={strokeDashoffset} />
```

**Conteo con brillo** (13):

```tsx
const t = progress(f, at, 30, Easing.out(Easing.cubic));
const value = Math.round(interpolate(t, [0, 1], [0, 37]));
const glow = interpolate(t, [0.8, 1], [0, 1], {extrapolateLeft: 'clamp'});
<div style={{fontVariantNumeric: 'tabular-nums', textShadow: `0 0 ${24 * glow}px ${colors.accentGlow}`}}>{value} %</div>
```

Usa `tabular-nums` (o una mono) para que la cifra no baile mientras cuenta.

**Sello** (16):

```tsx
const s = spring({frame: f - at, fps, config: {damping: 10, stiffness: 180, mass: 0.8}});
<div style={{transform: `scale(${interpolate(s, [0, 1], [2.4, 1])}) rotate(-8deg)`, opacity: Math.min(1, s * 3)}}>FALSO POSITIVO</div>
```

**Péndulo amortiguado** (17):

```tsx
const t = Math.max(0, f - at) / fps;
const angle = 14 * Math.exp(-2.2 * t) * Math.cos(2 * Math.PI * 1.1 * t);
<div style={{transformOrigin: '50% 0', transform: `rotate(${angle}deg)`}}>$ 19</div>
```

**Latigazo como presentación de `TransitionSeries`** (8): una presentación propia recibe `presentationProgress` y `presentationDirection` (`entering` o `exiting`).

```tsx
import type {TransitionPresentation, TransitionPresentationComponentProps} from '@remotion/transitions';

const Whip: React.FC<TransitionPresentationComponentProps<Record<string, never>>> = ({children, presentationProgress: p, presentationDirection}) => {
  const out = presentationDirection === 'exiting';
  const y = out ? -p * 1920 : (1 - p) * 1920;
  const blur = Math.sin(Math.PI * p) * 70;        // pico de desenfoque a la mitad
  return <AbsoluteFill style={{transform: `translateY(${y}px)`, filter: `blur(${blur}px)`}}>{children}</AbsoluteFill>;
};
export const whip = (): TransitionPresentation<Record<string, never>> => ({component: Whip, props: {}});
// uso: <TransitionSeries.Transition presentation={whip()} timing={linearTiming({durationInFrames: 6, easing: Easing.bezier(0.7, 0, 0.25, 1)})} />
```

**Objetos 2.5D** (21): las caras son SVG planos en un mundo 3D de CSS. Los filtros (`blur`, `drop-shadow`) **no** van sobre un elemento con `preserve-3d`: aplanan el mundo; van en un envoltorio externo.

```tsx
<div style={{filter: 'drop-shadow(0 0 12px rgba(96,165,250,.5))'}}>          {/* filtros afuera */}
  <div style={{perspective: 1400}}>
    <div style={{transformStyle: 'preserve-3d', transform: `rotateX(-22deg) rotateY(${-28 + Math.sin(f / 40) * 3}deg)`}}>
      <svg style={{position: 'absolute', transform: 'translateZ(0)'}}>{/* base de la laptop */}</svg>
      <svg style={{position: 'absolute', transformOrigin: '50% 100%', transform: `rotateX(${interpolate(progress(f, 42, 20), [0, 1], [90, -10])}deg)`}}>{/* tapa */}</svg>
    </div>
  </div>
</div>
```

Cada objeto expone las mismas props de movimiento (`at`, `enter` drop/rise/pop/focus/flip/swing, `idle` float/sway/turn/breathe, `outAt`, `exit`, cámara) más sus acciones (`lidOpenAt`, `screenOnAt`, `flipAt`, `markAt`, `scanAt`, `strikeAt`, `growAt`, `tiltAt`), así el prompt los pide sin escribir código:

```text
ITEM Laptop · size 400 · enter drop · idle float · lidOpenAt 42 · screenOnAt 72 · exit blur at out
ITEM Scale · leftLabel "ahorra" · rightLabel "no ahorra" · tilt -6 at 90 · tilt2 5 at 135
```

**Light leak sobre un corte** (22): requiere `Config.setChromiumOpenGlRenderer('angle')` en `remotion.config.ts` (y la opción equivalente en las APIs de Node).

```tsx
<TransitionSeries.Overlay durationInFrames={24}>
  <LightLeakOverlay />    {/* <Solid effects={[lightLeak({progress})]} /> */}
</TransitionSeries.Overlay>
```

Un tono ajustado a la paleta (en el caso real, `hueShift` 185 en vez de 210, que se veía verde azulado), opacidad 0,5 y nunca sobre texto que se lee.

## 4.2 Rendimiento

* El desenfoque es el efecto más caro: con 2–3 elementos desenfocándose a la vez el render no se notó más lento; con muchos, precalcula o reduce.
* JPEG para los cuadros (por defecto) salvo transparencia.
* `npx remotion benchmark` para elegir `--concurrency`.
* Referencia medida en una laptop: un video de 81,5 s se renderizó en 54 s (9:16) y 50 s (4:5); un borrador a 0,4 de escala y sin audio, en 29 s.
