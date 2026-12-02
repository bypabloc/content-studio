import {useCurrentFrame} from 'remotion';
import {type IconName, LineIcon} from './icons';
import {focus, toStyle} from './motion';
import {colors, radii, shadows, sizes} from './tokens';

// Tarjeta de nota: título, texto y un ícono de línea opcional que se dibuja al entrar.
export const NoteCard: React.FC<{
  title: string;
  body: string;
  at: number;
  outAt?: number;
  icon?: IconName;
  width?: number;
}> = ({title, body, at, outAt, icon, width = 860}) => {
  const frame = useCurrentFrame();
  return (
    <div
      style={{
        width,
        display: 'flex',
        gap: 32,
        alignItems: 'center',
        padding: '40px 44px',
        borderRadius: radii.card,
        backgroundColor: colors.card,
        border: `1px solid ${colors.cardBorder}`,
        boxShadow: shadows.card,
        ...toStyle(focus(frame, at, outAt)),
      }}
    >
      {icon ? <LineIcon name={icon} at={at + 4} size={96} /> : null}
      <div style={{display: 'flex', flexDirection: 'column', gap: 12}}>
        <div style={{fontSize: sizes.cardTitle, fontWeight: 600, color: colors.text}}>{title}</div>
        <div style={{fontSize: sizes.cardText, lineHeight: 1.3, color: colors.muted}}>{body}</div>
      </div>
    </div>
  );
};

// Tarjeta chica con una cifra y su etiqueta.
export const StatCard: React.FC<{value: string; label: string; at: number; outAt?: number}> = ({
  value,
  label,
  at,
  outAt,
}) => {
  const frame = useCurrentFrame();
  return (
    <div
      style={{
        minWidth: 300,
        padding: '30px 36px',
        borderRadius: radii.cardSmall,
        backgroundColor: colors.cardRaised,
        border: `1px solid ${colors.cardBorder}`,
        boxShadow: shadows.card,
        ...toStyle(focus(frame, at, outAt)),
      }}
    >
      <div style={{fontSize: sizes.stat, fontWeight: 800, color: colors.accent, textShadow: shadows.textGlow}}>{value}</div>
      <div style={{fontSize: sizes.cardText, color: colors.muted}}>{label}</div>
    </div>
  );
};
