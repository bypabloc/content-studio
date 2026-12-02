import type {z} from 'zod';
import {Sequence} from 'remotion';
import type {violetNightCatalogSchema} from '../catalog';
import {
  Caption,
  Check,
  CountSfx,
  Counter,
  Headline,
  Kicker,
  Label,
  LineIcon,
  NoteCard,
  Phone,
  ProgressBar,
  Sfx,
  Shot,
  Signature,
  Sparkle,
  Stage,
  Stamp,
  StatCard,
  TypingSfx,
  zones,
} from '../themes/violet-night';

const SCENE = 150;
const OUT = SCENE - 14; // el paneo de salida dura 14 cuadros

const Content: React.FC<{children: React.ReactNode; gap?: number}> = ({children, gap = 48}) => (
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
      gap,
    }}
  >
    {children}
  </div>
);

const Opening: React.FC = () => (
  <Shot enter="focus" exit="pan" outAt={OUT}>
    <Kicker text="Catálogo del tema" at={8} />
    <Headline text="Ideas que _brillan_" at={14} y={zones.headlineY + 40} />
    <Content>
      <Sparkle at={50} size={120} />
    </Content>
    <Caption chunks={[{at: 30, text: 'Cada *color* sale medido'}, {at: 80, text: 'y cada *cuadro* también'}]} outAt={OUT} />
    <Sfx kind="reveal" at={14} />
    <Sfx kind="pop" at={50} />
  </Shot>
);

const Chat: React.FC = () => (
  <Shot enter="pan" exit="pan" outAt={OUT}>
    <Label text="Chat" at={6} style={{position: 'absolute', top: zones.kickerY, width: '100%', textAlign: 'center'}} />
    <Content>
      <Phone
        at={4}
        title="Asistente"
        typeText="Resume esta nota"
        typeAt={18}
        sendAt={48}
        reply={['Claro: tres ideas clave', 'y un siguiente paso.']}
        replyAt={58}
        width={560}
        height={820}
      />
    </Content>
    <Caption chunks={[{at: 10, text: 'Un *chat* que se escribe solo'}]} outAt={OUT} />
    <TypingSfx at={18} chars={16} />
    <Sfx kind="click" at={48} />
    <Sfx kind="reveal" at={58} />
  </Shot>
);

const Notes: React.FC = () => (
  <Shot enter="pan" exit="pan" outAt={OUT} settle="rise">
    <Content gap={56}>
      <NoteCard title="Nota de reunión" body="Tres decisiones y un responsable" icon="document" at={10} />
      <div style={{display: 'flex', alignItems: 'center', gap: 40}}>
        <LineIcon name="brain" at={36} size={140} />
        <Check at={66} />
      </div>
      <Label text="Listo para publicar" at={72} />
    </Content>
    <Caption chunks={[{at: 10, text: 'Tarjetas con *íconos* de línea'}]} outAt={OUT} />
    <Sfx kind="land" at={10} />
    <Sfx kind="page" at={36} />
    <Sfx kind="chime" at={66} />
  </Shot>
);

const Numbers: React.FC = () => (
  <Shot enter="pan" exit="pan" outAt={OUT}>
    <Content gap={60}>
      <Counter from={0} to={87} suffix="%" label="Precisión" at={8} countAt={14} />
      <ProgressBar value={0.87} at={56} />
      <StatCard value="3×" label="más rápido" at={80} />
    </Content>
    <Caption chunks={[{at: 10, text: 'Cifras que *cuentan*'}]} outAt={OUT} />
    <Sfx kind="rise" at={8} />
    <CountSfx at={14} />
    <Sfx kind="land" at={56} />
    <Sfx kind="pop" at={80} />
  </Shot>
);

const Icons: React.FC = () => (
  <Shot enter="pan" exit="pan" outAt={OUT}>
    <Content gap={70}>
      <div style={{display: 'flex', gap: 60}}>
        <LineIcon name="chart" at={8} />
        <LineIcon name="play" at={16} />
        <LineIcon name="quote" at={24} />
      </div>
      <Stamp text="Aprobado" at={68} />
      <Sparkle at={92} />
    </Content>
    <Caption chunks={[{at: 10, text: 'Íconos que se *dibujan*'}]} outAt={OUT} />
    <Sfx kind="switch" at={8} />
    <Sfx kind="land" at={68} />
    <Sfx kind="pop" at={92} />
  </Shot>
);

const Closing: React.FC<{title: string; signature: string}> = ({title, signature}) => (
  <Shot enter="pan" exit="focus" outAt={SCENE - 8} settle="push">
    <Headline text={title} at={10} y={760} />
    <Signature text={signature} at={40} />
    <Caption chunks={[{at: 20, text: 'Todo en *código*'}]} outAt={SCENE - 12} />
    <Sfx kind="reveal" at={10} />
    <Sfx kind="chime" at={40} />
  </Shot>
);

// Seis escenas de 150 cuadros con textos de relleno que muestran cada componente del tema con su sonido.
export const VioletNightCatalog: React.FC<z.infer<typeof violetNightCatalogSchema>> = ({title, signature}) => {
  const scenes = [<Opening />, <Chat />, <Notes />, <Numbers />, <Icons />, <Closing title={title} signature={signature} />];
  return (
    <Stage>
      {scenes.map((scene, index) => (
        <Sequence key={index} from={index * SCENE} durationInFrames={SCENE} name={`scene-${index + 1}`}>
          {scene}
          {index > 0 ? <Sfx kind="pan" at={0} /> : null}
        </Sequence>
      ))}
    </Stage>
  );
};
