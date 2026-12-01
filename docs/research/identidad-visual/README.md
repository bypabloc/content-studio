# Identidad visual propia con React, Tailwind 4 y shadcn (diciembre de 2026)

Investigación del 2026-12-01. La pregunta: cómo se le da una identidad propia a una UI hecha con React 19, Tailwind CSS 4 (configuración CSS-first) y shadcn v4 sobre Base UI, para que Content Studio deje de verse como «shadcn por defecto» (zinc, acento violeta, Geist, radios grandes, sombras suaves en todo). La segunda parte aplica lo investigado: la identidad **Señal** y la migración de la UI (spec 040).

**Método**: seis rondas de búsqueda en fuentes primarias (documentación de shadcn, Tailwind, W3C, Microsoft, Radix, blogs de diseño de Linear, Figma, Adobe y Descript) y mediciones propias del 2026-12-01: las fuentes candidatas descargadas de `google/fonts` y medidas con fontTools, los contrastes de cada token calculados con la fórmula WCAG desde oklch, el paquete `shadcn` 4.23.0 y `lucide-react` 1.80.0 instalados. Lo marcado **no verificado** no se confirmó en una fuente primaria.

## Índice

| Archivo | Tema |
| :--- | :--- |
| [01-arquitectura-de-tokens.md](01-arquitectura-de-tokens.md) | Cómo personaliza shadcn v4 + Tailwind 4: capas de tokens, `@theme inline`, `data-slot`, presets, registries, DTCG |
| [02-color.md](02-color.md) | OKLCH, escalas de 12 pasos, neutros teñidos, acento, estados, modo oscuro, contraste WCAG y APCA |
| [03-tipografia.md](03-tipografia.md) | Fuentes OFL medidas (ejes, cifras tabulares, cobertura, peso), autoalojarlas en Tauri y la escala |
| [04-forma-densidad-movimiento.md](04-forma-densidad-movimiento.md) | Radios, densidad, tamaño de objetivo, elevación, foco y movimiento (Windows 11, Fluent 2, WCAG) |
| [05-referentes.md](05-referentes.md) | Herramientas creativas (Figma, Linear, Spectrum 2, Ableton, Logic, Descript) y el «look genérico» |
| [06-hacer-cumplir.md](06-hacer-cumplir.md) | Cómo se sostiene en el código: lint, pruebas de contraste, capturas, revisión |
| [07-identidad-senal.md](07-identidad-senal.md) | La identidad elegida para Content Studio, sus tokens y cómo se migró la UI |

## Resumen

| Palanca | Qué cambia la identidad | Costo | Hallazgo |
| :--- | :--- | :--- | :--- |
| **Tokens semánticos** (`--background`, `--primary`…) en `:root` y `.dark` | Toda la app sin tocar componentes | Bajo | Es el mecanismo oficial de shadcn; cambiar solo `--primary` no alcanza |
| **Neutros teñidos** | El «clima» de la app (frío, cálido) | Bajo | Croma 0,004–0,012 hacia el matiz de marca; Linear pasó de azul frío a gris cálido (2026) |
| **Un acento reservado** | Qué se lee como «activo» | Bajo | Playhead, selección, acción principal y foco; si todo lleva acento, nada destaca |
| **Tipografía propia** | La voz de la app | Bajo (90 KB por fuente) | Inter y Geist son la señal más citada del «look por defecto» |
| **Radio y densidad** | Herramienta profesional frente a sitio de marketing | Medio (clases en los átomos) | Windows 11: 4 px en controles, 8 px en superficies; WCAG 2.5.8 pide 24 px, no 44 |
| **Elevación** | Profundidad sin ruido | Bajo | En oscuro, por luminosidad de la superficie; sombra solo en lo que flota |
| **Elementos de firma** | Que se reconozca en una captura | Medio | Marca, indicador de sección activa, etiquetas en mono, números tabulares |
| **Hacerla cumplir** | Que no se degrade | Medio | Prueba de contraste de tokens y prohibir colores sueltos en las pantallas |

## Hallazgos que cambian el diseño

1. **La identidad vive en los tokens, no en los componentes.** shadcn copia el código, pero sus clases leen variables (`bg-primary`, `rounded-lg` = `calc(var(--radius) …)`). Cambiar `:root`/`.dark`, `--radius` y `--font-*` mueve el 80 % del aspecto. Los átomos propios (`UIButton`, `UICard`) hacen el resto: `shadcn/` no se edita.
2. **`@theme inline` funciona con modo oscuro por clase.** Una guía comunitaria decía que no; la app lo usa desde la spec 008 y el modo oscuro cambia en vivo (capturas del 2026-12-01). `inline` hace que la utilidad use la variable (`var(--primary)`) en vez de copiar el valor.
3. **El acento en claro y en oscuro no puede ser el mismo color.** Un ámbar que da 9:1 sobre grafito da 2:1 sobre blanco. La solución medida: latón (L 0,55) en claro con texto blanco (4,9:1) y ámbar (L 0,80) en oscuro con texto tinta (9,5:1).
4. **44 px de alto en todo es de celular.** WCAG 2.5.8 (AA) pide 24×24 px; 44 px es 2.5.5 (AAA). En escritorio con mouse, 36 px deja la UI densa con margen.
5. **Los colores del contenido no son de la identidad.** Los colores de un hablante, de un marcador, de una palabra clave o de un estilo de subtítulo son datos del usuario y salen en su archivo: quedan como están. Lo que la UI pinta (ondas, foco, gráficos) sale de tokens.
6. **Fuente: medir antes de elegir.** Hanken Grotesk no trae `tnum`; Instrument Sans sí, y además tiene eje de ancho (75–100) para títulos compactos. Las mono son tabulares por construcción.

La identidad aplicada y sus decisiones están en [07-identidad-senal.md](07-identidad-senal.md).
