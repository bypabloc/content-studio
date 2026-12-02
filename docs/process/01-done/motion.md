---
modulo: motion
actualizada: 2026-12-01
---

# Motion graphics

## Qué resuelve

Videos de motion graphics hechos con código (Remotion): títulos que entran palabra por palabra, contadores, tarjetas, maquetas de chat e íconos que se dibujan, con un tema medido y sus efectos de sonido. Un mismo lienzo sale en 9:16, 4:5, 1:1 y 16:9.

## Qué hace hoy

- Motor `remotion` bajo demanda: `uv run studio engines install remotion --accept-license` baja Node 24 portable (sha256 fijado), corre `npm ci` del lock versionado y el Chrome headless de Remotion. Sin `--accept-license`, sale con 2 y `engine_license_required`.
- `uv run studio motion list`: una línea JSON por composición (id, tema, formatos, duración).
- `uv run studio motion render --composition violet-night-catalog --format 9x16 [--props props.json]`: trabajo `motion.render` de CPU; deja `<composición>-<formato>.mp4` (H.264, 30 fps, AAC) y `result.json` en `out/motion/<fecha>-<id>-<composición>/`.
- Tema **violet-night**: tokens medidos, 20 componentes (`Stage`, `Background`, `Shot`, `Caption`, `Kicker`, `Headline`, `Label`, `Signature`, `LineIcon`, `Check`, `Sparkle`, `Phone`, `UserBubble`, `AiReply`, `NoteCard`, `StatCard`, `Counter`, `ProgressBar`, `Stamp`, `Sfx`) y 11 SFX sintetizados con stdlib a -1 dBFS. La composición `violet-night-catalog` (30 s) los muestra todos.
- Las reglas del código de animación (sin `Math.random`, CSS animado, timers ni hex fuera de `tokens.ts`) las exige `tests/validators/test_motion_sources.py`.

## Dónde vive

- Proyecto Remotion: `server/motion/` (`src/`, `scripts/render.mjs`, `scripts/catalog.mjs`, `catalog.json`).
- Server: `server/src/content_studio/motion/` (`catalog`, `engine`, `sfx`, `render_main`), `services/motion_render.py`, `cli/motion.py`, `cli/engines.py` y la receta `engines/recipes/remotion.json`.
- Agentes: regla `.agents/rules/motion.md` y la skill oficial `.agents/skills/remotion/` (con su espejo en `.claude/`).
- Pruebas: `server/tests/unit/src/content_studio/motion/`, `services/test_motion_render.py`, `cli/test_motion.py`, `cli/test_engines.py`, `tests/validators/test_motion_sources.py` y `server/tests/integration/test_motion.py` (`-m local`).
- Decisiones: `docs/process/WARNING/048-motion-base.md`; pendiente `docs/process/PENDING/048-fuentes-sin-red.md`.

## Historial

- 2026-12-01: motor remotion, proyecto con el tema violet-night, SFX, `motion.render` y `studio motion` (spec 048).
