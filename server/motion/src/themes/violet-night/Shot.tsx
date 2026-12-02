import type {ReactNode} from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {combine, focusIn, focusOut, panIn, panOut, type Pose, rise, settle, type SettleMode, toStyle} from './motion';

type Enter = 'focus' | 'pan' | 'rise' | 'none';
type Exit = 'focus' | 'pan' | 'none';

const NONE: Pose = {opacity: 1, blur: 0, x: 0, y: 0, scale: 1};

const entering = (kind: Enter, frame: number, at: number): Pose => {
  if (kind === 'focus') return focusIn(frame, at);
  if (kind === 'pan') return panIn(frame, at);
  if (kind === 'rise') return rise(frame, at);
  return NONE;
};

const leaving = (kind: Exit, frame: number, outAt?: number): Pose => {
  if (kind === 'focus') return focusOut(frame, outAt);
  if (kind === 'pan') return panOut(frame, outAt);
  return NONE;
};

// Una escena: entra, se asienta y sale. `at` y `outAt` son cuadros locales a su Sequence.
export const Shot: React.FC<{
  children: ReactNode;
  at?: number;
  outAt?: number;
  enter?: Enter;
  exit?: Exit;
  settle?: SettleMode;
}> = ({children, at = 0, outAt, enter = 'focus', exit = 'pan', settle: mode = 'none'}) => {
  const frame = useCurrentFrame();
  const pose = combine(entering(enter, frame, at), settle(frame, at, mode), leaving(exit, frame, outAt));
  return <AbsoluteFill style={toStyle(pose)}>{children}</AbsoluteFill>;
};
