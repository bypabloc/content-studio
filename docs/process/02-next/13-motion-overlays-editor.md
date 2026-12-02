---
prioridad: 13
estado: PEN
---

# Motion como capa del Editor

- **Objetivo**: usar una pieza de motion (un titular, un contador, un tercio inferior) encima de un video en el Editor.
- **Alcance**: render con canal alfa (ProRes 4444 o WebM VP9 con alfa) de una composición sin fondo e importarla como capa; la línea de tiempo del Editor marca su inicio. Fuera: editar las props desde el Editor.
- **Qué lo habilita hoy**: el Editor con capas, fusión y keyframes (spec 017) y `motion.render` (048). Investigación: [remotion-video](../../research/remotion-video/05-casos-de-uso.md).
- **Dependencias**: spec 048.
- **Preguntas abiertas**: ¿ProRes 4444 o WebM con alfa, según lo que lea mejor el compositor del Editor?
