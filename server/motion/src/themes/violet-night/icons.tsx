import {evolvePath} from '@remotion/paths';
import {Easing, useCurrentFrame} from 'remotion';
import {progress, toStyle} from './motion';
import {colors, motion, shadows} from './tokens';

// Íconos de línea en una grilla de 48: cada trazo se dibuja con evolvePath.
const PATHS = {
  brain: [
    'M22 10 C16 10 12 14 13 19 C8 20 7 27 11 30 C9 35 13 40 19 39 C20 41 22 42 22 42 L22 10',
    'M26 10 C32 10 36 14 35 19 C40 20 41 27 37 30 C39 35 35 40 29 39 C28 41 26 42 26 42 L26 10',
  ],
  document: ['M13 6 L29 6 L36 13 L36 42 L13 42 Z', 'M29 6 L29 13 L36 13', 'M18 22 L31 22', 'M18 29 L31 29', 'M18 36 L26 36'],
  chart: ['M8 41 L41 41', 'M13 35 L13 25', 'M21 35 L21 17', 'M29 35 L29 22', 'M37 35 L37 11'],
  play: ['M24 6 C34 6 42 14 42 24 C42 34 34 42 24 42 C14 42 6 34 6 24 C6 14 14 6 24 6', 'M20 16 L32 24 L20 32 Z'],
  quote: ['M20 14 C13 16 10 21 10 28 L10 36 L19 36 L19 27 L12 27', 'M38 14 C31 16 28 21 28 28 L28 36 L37 36 L37 27 L30 27'],
} as const;

export type IconName = keyof typeof PATHS;

export const LineIcon: React.FC<{
  name: IconName;
  at: number;
  size?: number;
  drawFrames?: number;
  dim?: boolean;
}> = ({name, at, size = 120, drawFrames = motion.draw, dim = false}) => {
  const frame = useCurrentFrame();
  const p = progress(frame, at, drawFrames, Easing.inOut(Easing.cubic));
  return (
    <svg width={size} height={size} viewBox="0 0 48 48" style={{opacity: p > 0 ? 1 : 0, overflow: 'visible'}}>
      {PATHS[name].map((d, index) => (
        <path
          key={index}
          d={d}
          fill="none"
          stroke={dim ? colors.iconDim : colors.icon}
          strokeWidth={2}
          strokeLinecap="round"
          strokeLinejoin="round"
          {...evolvePath(p, d)}
        />
      ))}
    </svg>
  );
};

const CHECK = 'M15 25 L21 31 L33 18';
const RING = 'M24 4 C35 4 44 13 44 24 C44 35 35 44 24 44 C13 44 4 35 4 24 C4 13 13 4 24 4';

// Check violeta con halo: el anillo aparece y la marca se dibuja.
export const Check: React.FC<{at: number; size?: number}> = ({at, size = 96}) => {
  const frame = useCurrentFrame();
  const ring = progress(frame, at, motion.focusIn.frames);
  const mark = progress(frame, at + 4, 10, Easing.inOut(Easing.cubic));
  return (
    <div style={{width: size, height: size, borderRadius: size, boxShadow: ring > 0 ? shadows.halo : 'none', opacity: ring}}>
      <svg width={size} height={size} viewBox="0 0 48 48">
        <path d={RING} fill={colors.cardRaised} stroke={colors.accent} strokeWidth={2.5} />
        <path d={CHECK} fill="none" stroke={colors.glow} strokeWidth={3.5} strokeLinecap="round" {...evolvePath(mark, CHECK)} />
      </svg>
    </div>
  );
};

const STAR = 'M24 2 C25 16 32 23 46 24 C32 25 25 32 24 46 C23 32 16 25 2 24 C16 23 23 16 24 2 Z';

// Destello de cuatro puntas que aparece con un pequeño rebote.
export const Sparkle: React.FC<{at: number; size?: number}> = ({at, size = 64}) => {
  const frame = useCurrentFrame();
  const p = progress(frame, at, 9, Easing.out(Easing.back(2.2)));
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 48 48"
      style={{...toStyle({opacity: Math.min(1, p), blur: 0, x: 0, y: 0, scale: p}), overflow: 'visible'}}
    >
      <path d={STAR} fill={colors.glow} />
    </svg>
  );
};
