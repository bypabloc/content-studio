---
modulo: motion
actualizada: 2026-12-02
---

# Motion graphics

## Qué resuelve

Videos de motion graphics hechos con código (Remotion): títulos que entran palabra por palabra, contadores, tarjetas, maquetas de chat e íconos que se dibujan, con un tema medido y sus efectos de sonido. Un mismo lienzo sale en 9:16, 4:5, 1:1 y 16:9.

## Qué hace hoy

- Motor `remotion` bajo demanda: `uv run studio engines install remotion --accept-license` baja Node 24 portable (sha256 fijado), corre `npm ci` del lock versionado y el Chrome headless de Remotion. Sin `--accept-license`, sale con 2 y `engine_license_required`.
- `uv run studio motion list`: una línea JSON por composición (id, tema, formatos, duración).
- `uv run studio motion render --composition violet-night-catalog --format 9x16 [--props props.json]`: trabajo `motion.render` de CPU; deja `<composición>-<formato>.mp4` (H.264, 30 fps, AAC) y `result.json` en `out/motion/<fecha>-<id>-<composición>/`.
- Tema **violet-night**: tokens medidos, 20 componentes (`Stage`, `Background`, `Shot`, `Caption`, `Kicker`, `Headline`, `Label`, `Signature`, `LineIcon`, `Check`, `Sparkle`, `Phone`, `UserBubble`, `AiReply`, `NoteCard`, `StatCard`, `Counter`, `ProgressBar`, `Stamp`, `Sfx`) y 11 SFX sintetizados con stdlib a -1 dBFS. La composición `violet-night-catalog` (30 s) los muestra todos.
- `uv run studio motion render --composition violet-night-narrated --narration N.wav --words words.json [--music M.wav] [--music-volume 0.18] [--props p.json]`: la narración con subtítulos por palabra (fragmentos de hasta 3 palabras), beats anclados a palabras (`Headline`, `Counter`, `StatCard`, `NoteCard`, `LineIcon`, `Stamp`, `Phone`), música con fundidos de 1 s y la mezcla normalizada a -14 LUFS. Dura la narración más 1,5 s. El `words.json` sale de un trabajo `transcribe`.
- `uv run studio motion analyze VIDEO`: trabajo `motion.analyze` de CPU que mide una referencia y deja hojas de contacto, tiras alrededor de cada corte, `palette.json` (k-means), `cuts.json` (cortes secos y transiciones por pantalla vacía), `audio-events.json` (eventos con clase) y `ficha.md` a medio llenar.
- `uv run studio motion pick VIDEO --at S --xy X,Y` da el color exacto de cada punto; `uv run studio motion compare REF OWN` da el ΔE de cada color y el cociente de la duración de escena. La skill `estilo-a-tema` guía de la referencia al tema.
- Sección **Motion** de la app (grupo Generar): elige la composición y el formato, arma las props desde el esquema de `catalog.json` (texto, número, interruptor, opciones, lista de textos y JSON para lo anidado) y toma narración, palabras y música del historial o de un archivo. «Vista previa» encola `motion.still` (los cuadros 0, mitad y final −45 como PNG a la resolución final) y «Renderizar» encola `motion.render` y muestra el video. Sin Remotion, un aviso lleva a Motores, que pide aceptar su licencia antes de instalar.
- `GET /motion/compositions` devuelve el catálogo y `engine_ready`, también sin el motor. `motion.still` (CPU) valida los cuadros contra la duración real (`invalid_still_frames`).
- El bundle de webpack se guarda en `<motor>/motion/cache/bundle-<clave>/` (sha256 de `server/motion/src/` y del lock) y se reutiliza mientras no cambien: medido el 2026-12-02, el primer `motion.still` tardó 89,5 s y el segundo 16,8 s.
- Por MCP: `studio_motion_compositions` (solo lectura) lista el catálogo y `studio_render_motion` encola `motion.render` con la composición, el formato, las props y los medios (`narration_path`, `words_path`, `music_path`, `music_volume`); se espera con `studio_wait_job`. `studio_submit_job` también acepta `motion.render`. El `words.json` de un `transcribe` sale en las salidas del trabajo, así lo encuentran el MCP y «Del historial» de la sección. Medido el 2026-12-02: la cadena narración → música → transcripción → `studio_render_motion` dio un MP4 de 29,2 s a -14,0 LUFS con pico -1,9 dBTP (`out/motion/spec-052/`).
- Las reglas del código de animación (sin `Math.random`, CSS animado, timers ni hex fuera de `tokens.ts`) las exige `tests/validators/test_motion_sources.py`.

## Dónde vive

- Proyecto Remotion: `server/motion/` (`src/`, `scripts/render.mjs`, `scripts/catalog.mjs`, `catalog.json`).
- Server: `server/src/content_studio/motion/` (`catalog`, `engine`, `sfx`, `track`, `bundle_cache`, `render_main`; y para el análisis `palette`, `cuts`, `audio_events`, `sheets`, `pick`, `compare`, `style_card`, `analyze_main`), `services/motion_render.py`, `services/motion_still.py`, `services/motion_analyze.py`, `api/routes/motion.py`, `mcp_server/catalog.py` y `tools.py`, `cli/motion.py`, `cli/engines.py` y la receta `engines/recipes/remotion.json`.
- Client: `client/src/features/motion/` (`MotionPage`, `PropsForm`, `MediaInputs`, `StillPreview`, `schemaFields`, `useMotion`) y la licencia en `features/engines/EngineCard.tsx`.
- Agentes: regla `.agents/rules/motion.md`, la skill oficial `.agents/skills/remotion/` y `estilo-a-tema` (con su espejo en `.claude/`).
- Pruebas: `server/tests/unit/src/content_studio/motion/`, `services/test_motion_render.py`, `cli/test_motion.py`, `cli/test_engines.py`, `tests/validators/test_motion_sources.py`, `server/tests/integration/test_motion.py` (`-m local`), `client/tests/unit/src/features/motion/`, `tests/e2e/motion/` y `tests/e2e/app-check/051-motion.check.ts`.
- Decisiones: `docs/process/WARNING/048-motion-base.md` y `049-estilo-a-tema.md`, `050-motion-audio.md` y `051-motion-ui.md`; pendientes `docs/process/PENDING/051-etiquetas-de-props.md` y `docs/process/PENDING/048-fuentes-sin-red.md`.

## Historial

- 2026-12-01: motor remotion, proyecto con el tema violet-night, SFX, `motion.render` y `studio motion` (spec 048).
- 2026-12-02: `studio motion analyze`, `pick` y `compare`, y la skill `estilo-a-tema` (spec 049).
- 2026-12-02: composición `violet-night-narrated` con narración, música, subtítulos y beats por palabra, a -14 LUFS (spec 050).
- 2026-12-02: sección Motion en la app, `motion.still` con el bundle en caché, `GET /motion/compositions` y la licencia de Remotion en Motores (spec 051).
- 2026-12-02: herramientas MCP `studio_motion_compositions` y `studio_render_motion` (spec 052).
