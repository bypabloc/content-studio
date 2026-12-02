---
name: estilo-a-tema
description: >
  Convierte uno o más videos de referencia en un tema de motion de content-studio midiéndolos: studio motion analyze,
  image-reader sobre hojas y tiras, motion pick, ficha de estilo, tema en server/motion/src/themes/ y comparación con
  motion compare. SIEMPRE invocar ANTES de escribir un tema nuevo desde una referencia. Usar cuando el usuario diga
  "imitar estilo", "imita este video", "tema como este video", "copiar el look", "haz un tema con este estilo".
---

# De un video de referencia a un tema de motion

Imitar un estilo es **medir**, no adivinar. La regla de fondo es [motion](../../rules/motion.md); la guía completa, [docs/research/remotion-video/03-imitar-estilos.md](../../../docs/research/remotion-video/03-imitar-estilos.md).

## 1. Qué se copia y qué no

| Se copia (el sistema) | No se copia |
| :--- | :--- |
| Paleta y roles de color, ritmo y duración de escena, tipografía **equivalente libre** (Google Fonts) medida por ancho, curvas de movimiento, layout, tipo de sonido por animación | Logos, marcas, nombres y textos, personas, caras y voces, fotos, la música y los sonidos grabados, el video mismo o cualquier cuadro de él |

Los videos de referencia son datos del usuario: se leen y nunca se mueven ni se modifican.

## 2. Pasos

1. **Medir** cada referencia: `uv run studio motion analyze <video>` → `out/motion/<fecha>-<id>-motion-analyze/` con `contact-*.png`, `strip-*.png`, `palette.json`, `cuts.json`, `audio-events.json` y `ficha.md` a medio llenar.
2. **Mirar** con el subagente `image-reader` (la ventana principal no abre imágenes; lo exige `image_read_guard.py`). Pregúntale cosas concretas sobre las hojas y las tiras: color y textura del fondo, tipografía (serif o sans, ancho, peso, mayúsculas), posición del titular, del contenido y de la narración, qué entra en cada corte y en cuántos cuadros se asienta.
3. **Colores exactos** con `uv run studio motion pick <video> --at <s> --xy <x>,<y>`: fondo en las esquinas, acento, texto principal y secundario. Cada color va a la ficha con su **rol** y cómo se midió.
4. **Completar `ficha.md`**: resumen, tipografía (fuente libre elegida por medida), layout a 1080×1920, items, animaciones (cuadros y curva con la tabla de la guía), transiciones y el mapa de sonido. Lo que no se pudo medir lleva `[estimado]`. Varias fichas que comparten sistema se agrupan en una familia.
5. **Escribir el tema** en `server/motion/src/themes/<tema>/` con la estructura de violet-night: `tokens.ts` (cada número con su medición en un comentario), componentes que solo leen tokens y reciben `at`, `sound.ts` con su mapa y los SFX en `content_studio/motion/sfx.py` si hacen falta nuevos. Su composición de catálogo con el esquema en `src/catalog.ts` y `<Composition>` en `Root.tsx`; regenera `catalog.json` (`node scripts/catalog.mjs --modules <motor>/app/node_modules`).
6. **Comparar**: `uv run studio motion render --composition <tema>-catalog`, `uv run studio motion analyze` del MP4 propio y `uv run studio motion compare <carpeta de la referencia> <carpeta propia>`. Objetivo: ΔE < 5 en los tres colores principales y la duración mediana de escena a ±10 % (`ratio` entre 0,9 y 1,1). Si no, corrige los tokens y repite.
7. **Entregar** las rutas de `out/motion/` (la referencia analizada, el catálogo propio y su comparación): el parecido lo decide el usuario.

## 3. Lo que mide `analyze` (y sus límites)

| Archivo | Cómo | Límite |
| :--- | :--- | :--- |
| `palette.json` | k-means sobre píxeles reales a 1 cuadro por segundo | Un acento que ocupa menos del 0,5 % no sale: búscalo con `pick` |
| `cuts.json` | Cortes secos con `scene` de ffmpeg y transiciones que pasan por la pantalla vacía | Un fundido entre dos escenas llenas puede no verse: confírmalo en las hojas |
| `audio-events.json` | Eventos sobre el fondo (ventanas de 10 ms) con clase `click`, `pop`, `whoosh`, `riser` o `tonal` | Con voz encima, la relación sonido–animación solo se estima |
