# 051: decisiones de la sección Motion y de la caché del bundle

- **Contexto**: la spec 051 dejó al ejecutor cómo reutilizar el bundle sin mezclar medios de trabajos distintos, cómo guardar la aceptación de la licencia desde Motores y cómo nombrar los campos del formulario.
- **Elegida**:
  - El bundle en caché (`<motor>/motion/cache/bundle-<clave>/`) se arma con un `public/` vacío. Cada trabajo copia ese bundle a `<salida>/bundle/`, le pone su propio `public/` (SFX y medios) y lo borra al terminar: dos trabajos nunca comparten la narración ni la música. El bundle nuevo se escribe en `bundle-<clave>.partial` y se publica con un `rename` solo si Node terminó bien.
  - `motion.still` valida los cuadros contra la duración real: con narración, la de la narración más 1,5 s (spec 050, AC-4); sin ella, `durationInFrames` del catálogo.
  - La vista previa pide los cuadros 0, mitad y final −45 según la duración del catálogo (con narración, el video real dura más; los cuadros siguen dentro).
  - Motores guarda `license.accepted.<motor>` con `PUT /settings` antes de pedir la instalación, y el diálogo se abre en cada «Instalar» de una receta con `accept_license` (no consulta el setting). `LicenseDialog` sigue en `features/narration/` con un `note` opcional; Motores lo importa de ahí.
  - `EnginesPage` suma el grupo «Motion (Remotion)»: sin él, Remotion no aparecía en Motores.
  - El nombre visible de cada campo es el de la prop en `catalog.json` (`title`, `kicker`): es dato de la composición. Traducirlos queda en [PENDING/051-etiquetas-de-props](../PENDING/051-etiquetas-de-props.md).
- **Descartadas**: servir el bundle en caché con el `public/` de un trabajo anterior (mezclaría medios); mover `LicenseDialog` a `shared/components` (pide un `UI*` nuevo con su ficha de componente, sin un tercer uso); consultar el setting antes de abrir el diálogo (otra consulta por tarjeta).
- **Cómo revertir**: `_bundle_flags` y `_publish` en `server/src/content_studio/motion/render_main.py`, `cachedBundle` en `server/motion/scripts/render.mjs`, `install` en `client/src/features/engines/EngineCard.tsx`.
- **Cómo comprobarla**: dos `motion.still` seguidos con el motor instalado: el segundo no muestra la etapa `bundling` larga y tarda menos (03-verificación §2).
