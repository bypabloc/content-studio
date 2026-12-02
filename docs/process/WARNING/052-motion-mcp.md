# 052: herramientas MCP de motion y la cadena integral

- **Contexto**: la spec 052 dejó al ejecutor cómo armar los `params` de `studio_render_motion` y la cadena integral destapó que el `words.json` de una transcripción no salía en `outputs`.
- **Elegida**:
  - `studio_render_motion` resuelve `narration_path`, `words_path` y `music_path` como las demás entradas (una ruta que no existe responde `input_not_found` sin encolar) y no manda lo que no vino; la validación la hace el server (`validation_failed` con los códigos de `motion_render.validate`).
  - `motion.render` entra en `MCP_KINDS`: `studio_submit_job` lo acepta y `studio_capabilities` lo lista. `motion.still` no (D-1).
  - `GET /jobs/{id}/outputs` suma `words.json` por nombre (no todo `.json`: `params.json` y otros siguen fuera, como pide el test de la Mezcla). Sin eso, ni el selector «Del historial» de Motion (051) ni un asistente por MCP encontraban las palabras con tiempos.
  - La cadena integral corrió con una base propia (`tmp/spec-052/mcp.db`): narración Qwen 0.6B con `yesid`, ACE-Step `lofi-chill` 40 s, transcripción y `violet-night-narrated` 9:16 (trabajos 1 a 4). Sus salidas se copiaron a `out/motion/spec-052/` del checkout principal, porque `worktree close` borra el `out/` del worktree.
- **Descartadas**: listar todos los `.json` de la carpeta (mete `params.json` en cada trabajo); armar la ruta de `words.json` en el cliente con `output_dir` (cada consumidor lo repetiría).
- **Cómo revertir**: `OUTPUT_NAMES` en `server/src/content_studio/api/routes/jobs.py`; `_motion` y `'motion.render'` en `MCP_KINDS` de `mcp_server/tools.py`.
- **Cómo comprobarla**: `studio_get_job` de un `transcribe` terminado muestra `words.json` en `outputs`; mirar y escuchar `out/motion/spec-052/violet-night-narrated-9x16.mp4` del checkout principal (29,2 s, -14,0 LUFS, pico -1,9 dBTP), junto a su narración, su música y su `words.json`.
