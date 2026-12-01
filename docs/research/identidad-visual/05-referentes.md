# Referentes: herramientas creativas y el «look genérico»

## Herramientas creativas

| Producto | Rasgo verificado | Fuente |
| :--- | :--- | :--- |
| Figma UI3 (oct. 2024) | El chrome se atenúa para que el trabajo quede al centro; paneles fijos | [Figma](https://www.figma.com/blog/our-approach-to-designing-ui3/) |
| Figma | Variables primitivas (rampas) y semánticas que las referencian por rol | [Illuminating dark mode](https://www.figma.com/blog/illuminating-dark-mode/) |
| Linear (mar. 2026) | «No compitas por atención que no te ganaste»: navegación atenuada, bordes con menos contraste, menos íconos; gris cálido ajustado por token para no verse sucio | [Linear](https://linear.app/now/behind-the-latest-design-refresh) |
| Linear (2024) | Tema generado desde pocas entradas (base, acento, contraste) en LCH | [Linear](https://linear.app/now/how-we-redesigned-the-linear-ui) (otro post lo matiza: contradictorio) |
| Adobe Spectrum 2 (dic. 2023) | Grises con más contraste, íconos de trazo más grueso, densidad y contraste ajustables | [Adobe](https://blog.adobe.com/en/publish/2023/12/12/adobe-unveils-spectrum-2-design-system-reimagining-user-experience-over-100-adobe-applications) |
| Ableton Live 12 | Menos ruido visual; tema que sigue al sistema; el color vive en pistas y clips | [CDM](https://cdm.link/ableton-live-12-everything-new/); «Ableton Sans»: no verificado |
| Logic Pro 11 | Color por tipo de pista y regiones que heredan el color | [Apple](https://support.apple.com/guide/logicpro-ipad/lpipf0071860/ipados) |
| Descript (mar. 2026) | Paleta nueva por una auditoría de contraste WCAG | [Descript](https://feedback.descript.com/changelog/release-roundupmarch-2nd-2026) |
| DaVinci Resolve 20 | Fondo gris neutro para juzgar color | Prensa ([PetaPixel](https://petapixel.com/2025/04/04/davinci-resolve-20-delivers-more-than-100-new-features/)); el fondo neutro: no verificado en fuente oficial |

Riverside, CapCut, Raycast y Arc no se investigaron.

## Qué hace que una herramienta de audio y video se sienta profesional y propia

1. **Neutro con tinte**, ni gris puro ni negro puro.
2. **Un acento reservado** para lo activo: playhead, selección, acción principal, foco.
3. **El color de categoría vive en el contenido** (pistas, hablantes, clips); el chrome queda neutro.
4. **Jerarquía por atenuación**: el contenido con contraste, la navegación y los bordes atenuados.
5. **Densidad**: controles compactos, sin aire de página de marketing.
6. **Números monoespaciados** en timecodes y medidores.
7. **Accesibilidad como base**: contraste medido.

## Señales del «look genérico» de shadcn y de la IA

* Inter o Geist sin ajustar; el violeta o índigo por defecto (`indigo-500`) y el gradiente violeta-azul ([DEV](https://dev.to/alanwest/why-every-ai-built-website-looks-the-same-blame-tailwinds-indigo-500-3h2p)).
* Radios grandes y sombras suaves en todo; tarjetas en todo.
* Íconos lucide con fondo de color en cada elemento.
* Botones de 44 px con texto en negrita de 16 px: la escala de un sitio móvil.

Content Studio tenía casi todas (zinc + violeta 293°, Geist, `rounded-2xl` + `shadow-ui` en cada tarjeta, `min-h-11` y `font-bold` en cada control): heredadas de klinikae en la spec 008.
