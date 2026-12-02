import type {CSSProperties} from 'react';
import {interpolateColors, useCurrentFrame} from 'remotion';
import {combine, focus, focusIn, focusOut, progress, toStyle} from './motion';
import {colors, motion, sizes, tracking, zones} from './tokens';

const band = (y: number): CSSProperties => ({
  position: 'absolute',
  left: zones.margin,
  right: zones.margin,
  top: y,
  display: 'flex',
  flexWrap: 'wrap',
  justifyContent: 'center',
  textAlign: 'center',
});

// `*negrita*` dentro de un texto de narración.
const emphasis = (text: string) =>
  text.split(/(\*[^*]+\*)/).map((part, index) =>
    part.startsWith('*') && part.endsWith('*') ? (
      <span key={index} style={{color: colors.text, fontWeight: 700}}>
        {part.slice(1, -1)}
      </span>
    ) : (
      <span key={index}>{part}</span>
    ),
  );

export type CaptionChunk = {at: number; text: string; until?: number};

// Narración abajo: un trozo a la vez; cada uno entra con desenfoque y sale justo antes del siguiente.
export const Caption: React.FC<{chunks: CaptionChunk[]; outAt?: number}> = ({chunks, outAt}) => {
  const frame = useCurrentFrame();
  const index = chunks.findLastIndex((chunk) => chunk.at <= frame);
  if (index < 0) return null;
  const chunk = chunks[index];
  const next = index + 1 < chunks.length ? chunks[index + 1].at - motion.captionOut.frames : outAt;
  const end = chunk.until !== undefined ? Math.min(chunk.until, next ?? chunk.until) : next;
  const enter = progress(frame, chunk.at, motion.captionIn.frames);
  const leave = end === undefined ? 0 : progress(frame, end, motion.captionOut.frames);
  return (
    <div
      style={{
        position: 'absolute',
        left: (1080 - zones.narrationWidth) / 2,
        width: zones.narrationWidth,
        top: zones.narrationY,
        transform: 'translateY(-50%)',
        textAlign: 'center',
      }}
    >
      <div
        style={{
          fontSize: sizes.narration,
          fontWeight: 500,
          lineHeight: 1.18,
          color: colors.narration,
          opacity: enter * (1 - leave),
          filter: `blur(${((1 - enter) * motion.captionIn.blur).toFixed(2)}px)`,
        }}
      >
        {emphasis(chunk.text)}
      </div>
    </div>
  );
};

// Antetítulo: palabra por palabra, 3 cuadros entre palabras.
export const Kicker: React.FC<{text: string; at: number; outAt?: number; y?: number}> = ({
  text,
  at,
  outAt,
  y = zones.kickerY,
}) => {
  const frame = useCurrentFrame();
  return (
    <div style={{...band(y), gap: '0 0.3em', fontSize: sizes.kicker, fontWeight: 500, color: colors.kicker}}>
      {text.split(' ').map((word, index) => (
        <span
          key={index}
          style={toStyle(combine(focusIn(frame, at + index * motion.kickerGap), focusOut(frame, outAt)))}
        >
          {word}
        </span>
      ))}
    </div>
  );
};

const Gradient: React.FC<{word: string; start: number}> = ({word, start}) => {
  const frame = useCurrentFrame();
  const last = Math.max(word.length - 1, 1);
  return (
    <>
      {[...word].map((letter, index) => {
        const target = interpolateColors(index / last, [0, 1], [colors.headlineFrom, colors.headlineTo]);
        const sweep = progress(frame, start + index * motion.sweep.stagger, motion.sweep.frames);
        return (
          <span key={index} style={{color: interpolateColors(sweep, [0, 1], [colors.text, target])}}>
            {letter}
          </span>
        );
      })}
    </>
  );
};

// Titular: una palabra cada 6 cuadros; `_palabra_` lleva el degradado, barrido letra por letra.
export const Headline: React.FC<{text: string; at: number; outAt?: number; y?: number}> = ({
  text,
  at,
  outAt,
  y = zones.headlineY,
}) => {
  const frame = useCurrentFrame();
  return (
    <div
      style={{
        ...band(y),
        gap: '0 0.24em',
        fontSize: sizes.headline,
        fontWeight: 700,
        letterSpacing: tracking.headline,
        lineHeight: 1.02,
        color: colors.text,
      }}
    >
      {text.split(' ').map((word, index) => {
        const start = at + index * motion.headlineWord;
        const accent = word.startsWith('_') && word.endsWith('_') && word.length > 2;
        return (
          <span key={index} style={{...toStyle(focus(frame, start, outAt)), whiteSpace: 'nowrap'}}>
            {accent ? <Gradient word={word.slice(1, -1)} start={start} /> : word}
          </span>
        );
      })}
    </div>
  );
};

// Etiqueta en violeta suave, mayúsculas espaciadas.
export const Label: React.FC<{text: string; at: number; outAt?: number; style?: CSSProperties}> = ({
  text,
  at,
  outAt,
  style,
}) => {
  const frame = useCurrentFrame();
  return (
    <div
      style={{
        fontSize: sizes.label,
        fontWeight: 600,
        letterSpacing: tracking.label,
        textTransform: 'uppercase',
        color: colors.accentSoft,
        ...style,
        ...toStyle(focus(frame, at, outAt)),
      }}
    >
      {text}
    </div>
  );
};

// Firma del cierre. El texto es obligatorio: el tema no trae ningún nombre por defecto.
export const Signature: React.FC<{text: string; at: number; outAt?: number}> = ({text, at, outAt}) => {
  const frame = useCurrentFrame();
  return (
    <div style={{...band(zones.signatureY), fontSize: sizes.cardText, fontWeight: 500, color: colors.muted}}>
      <span style={toStyle(focus(frame, at, outAt))}>{text}</span>
    </div>
  );
};
