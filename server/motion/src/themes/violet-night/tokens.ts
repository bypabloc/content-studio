// Tokens de violet-night. Cada valor sale de la ficha de la familia medida para la guía
// (docs/research/remotion-video/): píxeles de la referencia a 720 px de ancho × 1,5 = lienzo de 1080.
export const VN_CANVAS = {width: 1080, height: 1920} as const;

export const colors = {
  bg: '#0E0E10', // mediana de los píxeles de fondo en cuadros sin elementos
  edge: '#0A0A0B', // esquinas: viñeta medida en los bordes
  haze: '#1C1A25', // bruma violeta, anillo exterior de la elipse
  hazeCore: '#2A2540', // bruma violeta, núcleo (50 %, 80 %)
  text: '#FFFFFF', // titulares y negritas
  narration: '#E6E5EA', // texto de la narración en pantalla
  kicker: '#A3A2A7', // antetítulo
  muted: '#8E8D92', // textos apagados y firma
  headlineFrom: '#F9F8FC', // degradado del titular, inicio
  headlineTo: '#8985CB', // degradado del titular, final
  accent: '#8985CB', // violeta de acento: palabras clave, checks
  accentSoft: '#ADA8C8', // etiquetas
  glow: '#B9B1DF', // halos y brillo
  strike: '#9793AC', // tachado
  card: '#18181A', // tarjeta
  cardRaised: '#1E1E21', // tarjeta elevada
  cardBorder: 'rgba(255,255,255,0.07)', // borde de tarjeta
  divider: '#2A2A2C', // separador
  rail: '#303032', // riel de la barra de progreso
  phoneFrame: '#37363B', // marco del teléfono
  phoneBody: '#09090B', // cuerpo del teléfono
  phoneScreen: '#141416', // pantalla
  phoneHeader: '#1C1C1E', // cabecera del chat
  bubble: '#3C3B40', // burbuja del usuario
  field: '#252429', // campo de texto
  icon: '#C8C7CC', // línea de ícono
  iconDim: '#6E6D72', // línea tenue
  clear: 'rgba(0,0,0,0)', // transparente para los degradados
} as const;

// Tamaños en px a 1080 de ancho, medidos por altura de mayúscula y escalados.
export const sizes = {
  narration: 70,
  kicker: 36,
  headline: 129,
  counter: 160,
  counterLabel: 23,
  label: 21,
  cardTitle: 36,
  cardText: 29,
  stat: 80, // valor de StatCard: la mitad del contador
} as const;

export const tracking = {headline: '-0.04em', counterLabel: '0.18em', label: '0.14em'} as const;

export const radii = {card: 24, cardSmall: 16, bubble: 30, phone: 96, screen: 82} as const;

export const shadows = {
  card: '0 24px 60px rgba(0,0,0,0.55)', // sombra medida bajo las tarjetas
  halo: '0 0 46px rgba(185,177,223,0.42)', // halo de checks y contadores
  textGlow: '0 0 24px rgba(185,177,223,0.35)', // brillo de texto
} as const;

// Zonas en el lienzo de 1080×1920 (y medidas en la referencia × 1,5).
export const zones = {
  margin: 45,
  kickerY: 356,
  headlineY: 400,
  contentTop: 520,
  contentBottom: 1400,
  narrationY: 1491,
  narrationWidth: 960,
  signatureY: 1780,
} as const;

// Movimiento en cuadros a 30 fps, contados cuadro a cuadro en la referencia.
export const motion = {
  focusIn: {frames: 8, blur: 14, rise: 18},
  focusOut: {frames: 6, rise: 18},
  settle: {frames: 165, scale: 0.72, rise: 100},
  panOut: {frames: 14, x: -420, blur: 16},
  panIn: {frames: 18, x: 354, blur: 16, blurFrames: 13},
  captionIn: {frames: 5, blur: 10},
  captionOut: {frames: 3},
  kickerGap: 3,
  headlineWord: 6,
  sweep: {frames: 11, stagger: 1},
  count: 28,
  draw: 21,
  typing: 0.7,
  bubble: 4,
  replyLine: {frames: 6, gap: 8},
  stamp: {frames: 5, scale: 1.25, blur: 6},
  hazePeriods: [140, 230],
} as const;
