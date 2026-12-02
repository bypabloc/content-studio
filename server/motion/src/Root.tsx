import {Composition} from 'remotion';
import {CATALOG, violetNightCatalogSchema} from './catalog';
import {VioletNightCatalog} from './compositions/VioletNightCatalog';
import {FORMATS} from './formats';

const [catalog] = CATALOG;

// Cada composición del catálogo con su esquema; calculateMetadata fija el tamaño según `format` (D-7).
export const RemotionRoot: React.FC = () => (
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
);
