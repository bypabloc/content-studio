---
trigger: model_decision
description: Motion graphics con Remotion en server/motion/: dónde vive cada cosa, tres capas de un tema, lo prohibido y cómo se revisa
---

# Motion graphics con Remotion (server/motion/)

> Remotion convierte React en video cuadro a cuadro. Guía completa: [docs/research/remotion-video/](../../docs/research/remotion-video/README.md). Skill oficial fijada: `remotion` (`.agents/skills/remotion/`).

## Dónde vive cada cosa

| Qué | Dónde |
| :--- | :--- |
| Proyecto Remotion (temas, composiciones, scripts) | `server/motion/`: `src/Root.tsx`, `src/catalog.ts`, `src/themes/<tema>/`, `src/compositions/`, `scripts/render.mjs` y `scripts/catalog.mjs` |
| Catálogo que lee Python sin Node | `server/motion/catalog.json`, generado con `node scripts/catalog.mjs --modules <motor>/app/node_modules` |
| Server: catálogo, SFX, render | `server/src/content_studio/motion/` y el servicio `services/motion_render.py` (`motion.render`, CPU) |
| Motor `remotion` (Node portable, `node_modules`, Chrome headless, SFX) | Carpeta de motores: `<motores>/remotion/motion/`; se instala con `uv run studio engines install remotion --accept-license` |

```bash
uv run studio motion list
uv run studio motion render --composition violet-night-catalog --format 9x16 [--props props.json]   # → out/motion/
```

`node_modules` nunca va en el checkout: el bundler los resuelve desde el motor (`webpackOverride`). Editar un tema no pide reinstalar; cambiar `package.json` sí (y regenerar `package-lock.json` con el Node de la receta).

## Tres capas de un tema

1. **Tokens medidos** (`tokens.ts`): colores, tamaños, radios, sombras, zonas y movimiento en cuadros a 30 fps. Cada número lleva en un comentario cómo se midió. Es el único archivo con colores hex.
2. **Componentes** que solo leen tokens y reciben `at` (y `outAt`) en cuadros **locales** a su `<Sequence>`.
3. **Reglas del tema** (en su ficha y en la spec): dónde va el acento, cómo se cambia de escena, cuántos SFX por minuto.

Un tema nuevo desde un video de referencia: skill `estilo-a-tema` (`studio motion analyze`, `pick` y `compare`).

Una composición nueva: su esquema zod en `src/catalog.ts`, su `<Composition>` en `Root.tsx` y `catalog.json` regenerado (`-m local` comprueba que esté al día).

## Prohibido (lo hace cumplir `tests/validators/test_motion_sources.py`)

* `Math.random`: usa `random('semilla')` de `remotion`.
* Animaciones o transiciones CSS (`@keyframes`, `animation:`, `transition:`, clases `animate-*`), `setTimeout` y `setInterval`: todo se calcula desde `useCurrentFrame()`.
* Colores sueltos fuera de `tokens.ts`.
* Sonidos fuera del mapa del tema (`sound.ts`); los WAV se sintetizan en `content_studio/motion/sfx.py` y el repo no versiona audio.
* Datos personales, logos, marcas o fotos reales en un tema versionado: `Signature` no trae un nombre por defecto.

## Errores típicos del agente

| Error | Síntoma | Prevención |
| :--- | :--- | :--- |
| `loadFont()` sin argumentos | Timeout al renderizar | Pesos y subconjunto explícitos |
| Medir texto antes de que cargue la fuente | Anchos falsos, títulos partidos | `waitUntilDone()` antes de `measureText` |
| Assets fuera de `public/` o sin `staticFile` | 404 en el render | `render_main` arma el `public/` del trabajo |
| Composición sin registrar en `Root.tsx` | «Composition not found» | Esquema en `catalog.ts`, `<Composition>` y `catalog.json` juntos |
| Texto largo con salto automático | Palabra huérfana | `whiteSpace: 'nowrap'` por palabra y textos cortos |
| Muchos archivos a la vez | Diffs imposibles de revisar | Un componente o una escena por paso |

## Revisión

1. Borrador: `scripts/render.mjs --still <cuadro>` de los cuadros clave.
2. Hoja de contacto: `ffmpeg -i <mp4> -vf "fps=1,scale=270:-1,tile=6x5" -frames:v 1 tmp/<comando>/contact.png`; la abre `image-reader`, nunca la ventana principal.
3. Render final con `uv run studio motion render` y la medición de `verify-before-claiming-done.md` (ffprobe, LUFS y pico).
