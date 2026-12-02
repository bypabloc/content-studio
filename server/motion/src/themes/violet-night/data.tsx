import {Easing, interpolate, useCurrentFrame} from 'remotion';
import {focus, progress, toStyle} from './motion';
import {colors, motion, radii, shadows, sizes, tracking} from './tokens';

// Contador: de `from` a `to` en 28 cuadros con una curva poly(2,4) de ida y vuelta.
export const Counter: React.FC<{
  from: number;
  to: number;
  at: number;
  countAt: number;
  suffix?: string;
  label: string;
  outAt?: number;
}> = ({from, to, at, countAt, suffix = '', label, outAt}) => {
  const frame = useCurrentFrame();
  const value = interpolate(frame, [countAt, countAt + motion.count], [from, to], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.inOut(Easing.poly(2.4)),
  });
  return (
    <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', ...toStyle(focus(frame, at, outAt))}}>
      <div
        style={{
          fontSize: sizes.counter,
          fontWeight: 800,
          lineHeight: 1,
          color: colors.text,
          textShadow: shadows.textGlow,
          fontVariantNumeric: 'tabular-nums',
        }}
      >
        {Math.round(value)}
        <span style={{color: colors.accent}}>{suffix}</span>
      </div>
      <div
        style={{
          marginTop: 18,
          fontSize: sizes.counterLabel,
          fontWeight: 600,
          letterSpacing: tracking.counterLabel,
          textTransform: 'uppercase',
          color: colors.muted,
        }}
      >
        {label}
      </div>
    </div>
  );
};

// Barra de progreso: el relleno violeta crece hasta `value` (0 a 1) con el mismo tiempo del contador.
export const ProgressBar: React.FC<{value: number; at: number; width?: number; outAt?: number}> = ({
  value,
  at,
  width = 760,
  outAt,
}) => {
  const frame = useCurrentFrame();
  const fill = progress(frame, at + 4, motion.count, Easing.inOut(Easing.poly(2.4))) * value;
  return (
    <div style={{width, height: 18, borderRadius: 18, backgroundColor: colors.rail, ...toStyle(focus(frame, at, outAt))}}>
      <div
        style={{
          width: `${(fill * 100).toFixed(2)}%`,
          height: '100%',
          borderRadius: 18,
          backgroundColor: colors.accent,
          boxShadow: shadows.halo,
        }}
      />
    </div>
  );
};

// Sello: cae de 1,25 a 1 en 5 cuadros con desenfoque, inclinado.
export const Stamp: React.FC<{text: string; at: number}> = ({text, at}) => {
  const frame = useCurrentFrame();
  const p = progress(frame, at, motion.stamp.frames, Easing.out(Easing.quad));
  const scale = motion.stamp.scale + (1 - motion.stamp.scale) * p;
  return (
    <div
      style={{
        padding: '16px 34px',
        borderRadius: radii.cardSmall,
        border: `4px solid ${colors.accent}`,
        color: colors.glow,
        fontSize: sizes.cardTitle,
        fontWeight: 800,
        letterSpacing: tracking.label,
        textTransform: 'uppercase',
        opacity: p,
        filter: `blur(${((1 - p) * motion.stamp.blur).toFixed(2)}px)`,
        transform: `rotate(-6deg) scale(${scale.toFixed(4)})`,
      }}
    >
      {text}
    </div>
  );
};
