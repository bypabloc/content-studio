import type {CSSProperties} from 'react';
import {Easing, interpolate} from 'remotion';
import {motion} from './tokens';

export type Pose = {opacity: number; blur: number; x: number; y: number; scale: number};

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const still: Pose = {opacity: 1, blur: 0, x: 0, y: 0, scale: 1};

export const progress = (
  frame: number,
  at: number,
  frames: number,
  easing: (t: number) => number = Easing.out(Easing.cubic),
): number => interpolate(frame, [at, at + Math.max(frames, 1)], [0, 1], {...clamp, easing});

export const combine = (...poses: Pose[]): Pose =>
  poses.reduce(
    (a, b) => ({
      opacity: a.opacity * b.opacity,
      blur: a.blur + b.blur,
      x: a.x + b.x,
      y: a.y + b.y,
      scale: a.scale * b.scale,
    }),
    still,
  );

export const toStyle = (pose: Pose): CSSProperties => ({
  opacity: pose.opacity,
  filter: pose.blur > 0.05 ? `blur(${pose.blur.toFixed(2)}px)` : undefined,
  transform: `translate(${pose.x.toFixed(2)}px, ${pose.y.toFixed(2)}px) scale(${pose.scale.toFixed(4)})`,
});

export const focusIn = (frame: number, at: number): Pose => {
  const p = progress(frame, at, motion.focusIn.frames);
  return {...still, opacity: p, blur: (1 - p) * motion.focusIn.blur, y: (1 - p) * motion.focusIn.rise};
};

export const focusOut = (frame: number, outAt?: number): Pose => {
  if (outAt === undefined) return still;
  const p = progress(frame, outAt, motion.focusOut.frames, Easing.in(Easing.quad));
  return {...still, opacity: 1 - p, blur: p * motion.focusIn.blur, y: -p * motion.focusOut.rise};
};

export const focus = (frame: number, at: number, outAt?: number): Pose =>
  combine(focusIn(frame, at), focusOut(frame, outAt));

export const panIn = (frame: number, at: number): Pose => {
  const p = progress(frame, at, motion.panIn.frames);
  const sharp = progress(frame, at, motion.panIn.blurFrames);
  return {...still, opacity: Math.min(1, p * 2), x: (1 - p) * motion.panIn.x, blur: (1 - sharp) * motion.panIn.blur};
};

export const panOut = (frame: number, outAt?: number): Pose => {
  if (outAt === undefined) return still;
  const p = progress(frame, outAt, motion.panOut.frames, Easing.in(Easing.cubic));
  return {...still, opacity: 1 - p, x: p * motion.panOut.x, blur: p * motion.panOut.blur};
};

export type SettleMode = 'push' | 'rise' | 'none';

export const settle = (frame: number, at: number, mode: SettleMode): Pose => {
  if (mode === 'none') return still;
  const p = progress(frame, at, motion.settle.frames, Easing.out(Easing.exp));
  if (mode === 'push') return {...still, scale: motion.settle.scale + (1 - motion.settle.scale) * p};
  return {...still, y: (1 - p) * motion.settle.rise};
};

export const rise = (frame: number, at: number): Pose => {
  const p = progress(frame, at, motion.focusIn.frames);
  return {...still, opacity: p, y: (1 - p) * motion.settle.rise};
};

// Texto escrito a 0,7 caracteres por cuadro desde `at`.
export const typed = (frame: number, at: number, text: string, rate: number = motion.typing): string =>
  text.slice(0, Math.max(0, Math.floor((frame - at) * rate)));

export const typingFrames = (text: string, rate: number = motion.typing): number => Math.ceil(text.length / rate);
