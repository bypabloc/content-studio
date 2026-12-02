import {Composition} from 'remotion';
import {CATALOG, violetNightCatalogSchema, violetNightNarratedSchema} from './catalog';
import {VioletNightCatalog} from './compositions/VioletNightCatalog';
import {VioletNightNarrated} from './compositions/VioletNightNarrated';
import {FORMATS} from './formats';

const [catalog, narrated] = CATALOG;

// Cada composición del catálogo con su esquema; calculateMetadata fija el tamaño según `format` (D-7 de la spec 048)
// y, en la narrada, la duración que calcula render_main desde la narración (spec 050).
export const RemotionRoot: React.FC = () => (
  <>
    <Composition
      id={catalog.id}
      component={VioletNightCatalog}
      schema={violetNightCatalogSchema}
      defaultProps={violetNightCatalogSchema.parse({})}
      fps={catalog.fps}
      durationInFrames={catalog.durationInFrames}
      width={FORMATS['9x16'].width}
      height={FORMATS['9x16'].height}
      calculateMetadata={({props}) => FORMATS[props.format]}
    />
    <Composition
      id={narrated.id}
      component={VioletNightNarrated}
      schema={violetNightNarratedSchema}
      defaultProps={violetNightNarratedSchema.parse({})}
      fps={narrated.fps}
      durationInFrames={narrated.durationInFrames}
      width={FORMATS['9x16'].width}
      height={FORMATS['9x16'].height}
      calculateMetadata={({props}) => ({...FORMATS[props.format], durationInFrames: props.durationInFrames})}
    />
  </>
);
