import type {z} from 'zod';
import {Audio, interpolate, Sequence, staticFile, useVideoConfig} from 'remotion';
import type {violetNightNarratedSchema} from '../catalog';
import {
  Caption,
  CountSfx,
  Counter,
  Headline,
  type IconName,
  Kicker,
  LineIcon,
  NoteCard,
  Phone,
  Sfx,
  Shot,
  Signature,
  Stage,
  Stamp,
  StatCard,
  zones,
} from '../themes/violet-night';

type Props = z.infer<typeof violetNightNarratedSchema>;
type Beat = Props['beats'][number];

const PAN = 14; // cuadros del paneo de salida
const FADE = 30; // fundido de la música: 1 s al entrar y al salir
const TAIL = 45; // la firma ocupa el último 1,5 s

const text = (value: unknown, fallback = ''): string => (typeof value === 'string' ? value : fallback);
const number = (value: unknown, fallback = 0): number => (typeof value === 'number' ? value : fallback);

const Content: React.FC<{children: React.ReactNode}> = ({children}) => (
  <div
    style={{
      position: 'absolute',
      left: zones.margin,
      right: zones.margin,
      top: zones.contentTop,
      height: zones.contentBottom - zones.contentTop,
      display: 'flex',
      flexDirection: 'column',
      alignItems: 'center',
      justifyContent: 'center',
    }}
  >
    {children}
  </div>
);

// El componente que pide cada beat, con sus props; los que no son del tema no se dibujan.
const BeatView: React.FC<{beat: Beat}> = ({beat}) => {
  const p = beat.props;
  switch (beat.component) {
    case 'Headline':
      return <Headline text={text(p.text, ' ')} at={4} y={760} />;
    case 'Counter':
      return (
        <Content>
          <Counter from={number(p.from)} to={number(p.to, 100)} suffix={text(p.suffix)} label={text(p.label)} at={4} countAt={8} />
        </Content>
      );
    case 'StatCard':
      return (
        <Content>
          <StatCard value={text(p.value)} label={text(p.label)} at={4} />
        </Content>
      );
    case 'NoteCard':
      return (
        <Content>
          <NoteCard title={text(p.title)} body={text(p.body)} icon={text(p.icon) ? (text(p.icon) as IconName) : undefined} at={4} />
        </Content>
      );
    case 'LineIcon':
      return (
        <Content>
          <LineIcon name={(text(p.name) || 'play') as IconName} at={4} size={180} />
        </Content>
      );
    case 'Stamp':
      return (
        <Content>
          <Stamp text={text(p.text)} at={4} />
        </Content>
      );
    case 'Phone':
      return (
        <Content>
          <Phone
            at={4}
            title={text(p.title, 'Asistente')}
            typeText={text(p.typeText)}
            typeAt={10}
            sendAt={number(p.sendAt, 40)}
            reply={Array.isArray(p.reply) ? p.reply.map((line) => text(line)) : []}
            replyAt={number(p.replyAt, 52)}
            width={560}
            height={820}
          />
        </Content>
      );
  }
};

// Narración con subtítulos por palabra, beats anclados a palabras y música de fondo con fundidos (spec 050).
export const VioletNightNarrated: React.FC<Props> = ({kicker, title, beats, captions, audio, signature}) => {
  const {durationInFrames: total} = useVideoConfig();
  const intro = beats.length ? beats[0].at : total;
  const music = (frame: number): number =>
    audio.musicVolume * interpolate(frame, [0, FADE, total - FADE, total], [0, 1, 1, 0], {extrapolateRight: 'clamp'});
  return (
    <Stage>
      {intro > 0 ? (
        <Sequence from={0} durationInFrames={intro} name="intro">
          <Shot enter="focus" exit="pan" outAt={Math.max(intro - PAN, 0)}>
            <Kicker text={kicker} at={6} />
            <Headline text={title} at={10} y={zones.headlineY + 40} />
          </Shot>
          <Sfx kind="reveal" at={10} />
        </Sequence>
      ) : null}
      {beats.map((beat, index) => (
        <Sequence key={index} from={beat.at} durationInFrames={Math.max(beat.until - beat.at, 1)} name={`beat-${index + 1}`}>
          <Shot enter="focus" exit="pan" outAt={beat.until >= total ? undefined : Math.max(beat.until - beat.at - PAN, 0)}>
            <BeatView beat={beat} />
          </Shot>
          {beat.at > 0 ? <Sfx kind="pan" at={0} /> : null}
          <Sfx kind="pop" at={4} />
          {beat.component === 'Counter' ? <CountSfx at={8} /> : null}
        </Sequence>
      ))}
      <Caption chunks={captions} />
      {signature ? (
        <Sequence from={Math.max(total - TAIL, 0)} name="signature">
          <Signature text={signature} at={0} />
        </Sequence>
      ) : null}
      {audio.narration ? <Audio src={staticFile(audio.narration)} /> : null}
      {audio.music ? <Audio src={staticFile(audio.music)} volume={music} loop /> : null}
    </Stage>
  );
};
