# 051: etiquetas de las props de motion sin traducir

- **Qué**: el formulario de la sección Motion muestra el nombre de cada prop tal como está en `server/motion/catalog.json` (`title`, `kicker`, `keywords`, `beats`).
- **Por qué quedó así**: los nombres salen del esquema de cada composición; traducirlos pide una clave por prop o un `title` en el esquema de zod que el catálogo todavía no exporta.
- **Qué lo cierra**: un `title` traducible por prop (por ejemplo, `label.motion.prop.<nombre>` en los tres catálogos) que `PropsForm.tsx` use cuando exista, con la etapa `i18n` en verde.
- **Decisión relacionada**: [WARNING/051-motion-ui](../WARNING/051-motion-ui.md).
