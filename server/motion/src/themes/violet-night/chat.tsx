import {Easing, useCurrentFrame} from 'remotion';
import {combine, focusIn, progress, toStyle, typed} from './motion';
import {colors, motion, radii, shadows, sizes} from './tokens';

// Burbuja del usuario: entra en 4 cuadros con un leve crecimiento.
export const UserBubble: React.FC<{text: string; at: number}> = ({text, at}) => {
  const frame = useCurrentFrame();
  const p = progress(frame, at, motion.bubble, Easing.out(Easing.back(1.6)));
  return (
    <div
      style={{
        alignSelf: 'flex-end',
        maxWidth: '78%',
        padding: '20px 28px',
        borderRadius: radii.bubble,
        backgroundColor: colors.bubble,
        color: colors.text,
        fontSize: sizes.cardText,
        lineHeight: 1.25,
        transformOrigin: 'bottom right',
        ...toStyle({opacity: Math.min(1, p * 1.5), blur: 0, x: 0, y: 0, scale: 0.85 + 0.15 * p}),
      }}
    >
      {text}
    </div>
  );
};

// Respuesta en líneas: cada una entra en 6 cuadros, 8 cuadros después de la anterior.
export const AiReply: React.FC<{lines: string[]; at: number}> = ({lines, at}) => {
  const frame = useCurrentFrame();
  return (
    <div style={{display: 'flex', flexDirection: 'column', gap: 10, maxWidth: '88%'}}>
      {lines.map((line, index) => {
        const start = at + index * (motion.replyLine.frames + motion.replyLine.gap);
        const p = progress(frame, start, motion.replyLine.frames);
        return (
          <div
            key={index}
            style={{
              fontSize: sizes.cardText,
              lineHeight: 1.3,
              color: colors.narration,
              ...toStyle({opacity: p, blur: (1 - p) * 6, x: 0, y: (1 - p) * 10, scale: 1}),
            }}
          >
            {line}
          </div>
        );
      })}
    </div>
  );
};

// Teléfono con un chat: se escribe `typeText` desde `typeAt`, se envía en `sendAt` y llega la respuesta.
export const Phone: React.FC<{
  at: number;
  title: string;
  typeText: string;
  typeAt: number;
  sendAt: number;
  reply: string[];
  replyAt: number;
  width?: number;
  height?: number;
}> = ({at, title, typeText, typeAt, sendAt, reply, replyAt, width = 600, height = 860}) => {
  const frame = useCurrentFrame();
  const sent = frame >= sendAt;
  const draft = sent ? '' : typed(frame, typeAt, typeText);
  const caret = Math.floor(frame / 15) % 2 === 0 ? '|' : ' ';
  return (
    <div
      style={{
        width,
        height,
        padding: 12,
        borderRadius: radii.phone,
        backgroundColor: colors.phoneFrame,
        boxShadow: shadows.card,
        ...toStyle(combine(focusIn(frame, at))),
      }}
    >
      <div style={{width: '100%', height: '100%', padding: 10, borderRadius: radii.phone - 12, backgroundColor: colors.phoneBody}}>
        <div
          style={{
            width: '100%',
            height: '100%',
            borderRadius: radii.screen,
            backgroundColor: colors.phoneScreen,
            overflow: 'hidden',
            display: 'flex',
            flexDirection: 'column',
          }}
        >
          <div
            style={{
              height: 120,
              paddingTop: 52,
              textAlign: 'center',
              backgroundColor: colors.phoneHeader,
              color: colors.text,
              fontSize: sizes.cardText,
              fontWeight: 600,
            }}
          >
            {title}
          </div>
          <div style={{flex: 1, display: 'flex', flexDirection: 'column', gap: 26, padding: '34px 30px'}}>
            {sent ? <UserBubble text={typeText} at={sendAt} /> : null}
            {frame >= replyAt ? <AiReply lines={reply} at={replyAt} /> : null}
          </div>
          <div
            style={{
              margin: '0 24px 34px',
              padding: '18px 26px',
              minHeight: 74,
              borderRadius: radii.bubble,
              backgroundColor: colors.field,
              color: draft ? colors.text : colors.muted,
              fontSize: sizes.cardText,
            }}
          >
            {draft ? draft + caret : caret}
          </div>
        </div>
      </div>
    </div>
  );
};
