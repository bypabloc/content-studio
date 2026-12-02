import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {colors, motion} from './tokens';

const drift = (frame: number, period: number): number => Math.sin((frame / period) * Math.PI * 2);

// Bruma violeta: una elipse abajo al centro y otra arriba a la izquierda que derivan con senos lentos.
export const Background: React.FC = () => {
  const frame = useCurrentFrame();
  const [slow, slower] = motion.hazePeriods;
  const a = drift(frame, slow) * 4;
  const b = drift(frame, slower) * 3;
  const low = `radial-gradient(ellipse 75% 42% at ${50 + a}% ${80 + b}%, ${colors.hazeCore} 0%, ${colors.haze} 45%, ${colors.clear} 78%)`;
  const high = `radial-gradient(ellipse 60% 32% at ${16 + b}% ${10 + a}%, ${colors.haze} 0%, ${colors.clear} 72%)`;
  const vignette = `radial-gradient(ellipse 85% 70% at 50% 50%, ${colors.clear} 55%, ${colors.edge} 100%)`;
  return <AbsoluteFill style={{backgroundColor: colors.bg, backgroundImage: `${vignette}, ${high}, ${low}`}} />;
};
