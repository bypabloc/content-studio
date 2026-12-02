import {Audio, Sequence, staticFile} from 'remotion';
import {motion} from './tokens';
import {COUNT_EVERY, SFX, type SfxKind, sfxFile} from './sound';

// Un efecto del mapa en el cuadro `at` (local a la escena).
export const Sfx: React.FC<{kind: SfxKind; at: number}> = ({kind, at}) => (
  <Sequence from={at} layout="none" name={`sfx-${kind}`}>
    <Audio src={staticFile(sfxFile(kind))} volume={SFX[kind].volume} />
  </Sequence>
);

const ticks = (at: number, frames: number, every: number): number[] =>
  Array.from({length: Math.max(1, Math.floor(frames / every))}, (_, index) => at + index * every);

// Teclas mientras se escribe: un tic cada 3 cuadros durante lo que dura la escritura.
export const TypingSfx: React.FC<{at: number; chars: number}> = ({at, chars}) => (
  <>
    {ticks(at, Math.ceil(chars / motion.typing), 3).map((frame) => (
      <Sfx key={frame} kind="type" at={frame} />
    ))}
  </>
);

// Tics del contador durante sus 28 cuadros.
export const CountSfx: React.FC<{at: number}> = ({at}) => (
  <>
    {ticks(at, motion.count, COUNT_EVERY).map((frame) => (
      <Sfx key={frame} kind="count" at={frame} />
    ))}
  </>
);
