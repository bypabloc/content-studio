import type {ReactNode} from 'react';
import {AbsoluteFill, useVideoConfig} from 'remotion';
import {Background} from './Background';
import {fontFamily} from './fonts';
import {colors, VN_CANVAS} from './tokens';

// D-7: el lienzo de 1080×1920 se escala por ancho en 9:16 y por alto, centrado, en el resto; el fondo va a sangre.
export const Stage: React.FC<{children: ReactNode}> = ({children}) => {
  const {width, height} = useVideoConfig();
  const portrait = Math.abs(width / height - VN_CANVAS.width / VN_CANVAS.height) < 0.01;
  const scale = portrait ? width / VN_CANVAS.width : height / VN_CANVAS.height;
  return (
    <AbsoluteFill style={{backgroundColor: colors.bg, overflow: 'hidden', fontFamily}}>
      <Background />
      <div
        style={{
          position: 'absolute',
          width: VN_CANVAS.width,
          height: VN_CANVAS.height,
          left: (width - VN_CANVAS.width * scale) / 2,
          top: (height - VN_CANVAS.height * scale) / 2,
          transform: `scale(${scale})`,
          transformOrigin: 'top left',
        }}
      >
        {children}
      </div>
    </AbsoluteFill>
  );
};
