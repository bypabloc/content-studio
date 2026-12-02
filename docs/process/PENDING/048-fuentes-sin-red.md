# 048: las fuentes de Google se descargan al renderizar

- **Qué**: `@remotion/google-fonts` baja Inter Tight de Google Fonts en cada render; sin red, el render de motion falla o sale con una fuente de respaldo.
- **Por qué no se hizo**: fuera de alcance de la spec 048; empaquetar las fuentes pide versionar o descargar archivos `.woff2` con su licencia (OFL) y cargarlos con `@remotion/fonts`.
- **Cuándo**: antes de prometer motion sin conexión, o si un usuario reporta un render fallido sin red.
- **Quién**: agente.
- **Qué la cierra**: un paso de receta que baje las fuentes fijadas con sha256 a la carpeta del motor, `fonts.ts` con `loadFont` local y un render con la red desactivada.
