# Spec 052: contexto y decisión

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `052-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-052/` o `tmp/spec-052/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Precondición

```bash
for b in 048-motion-base 049-estilo-a-tema 050-motion-audio 051-motion-ui; do
  git log origin/dev --merges --oneline | grep -q "feature/$b" || echo "FALLA $b"
done
git cat-file -e origin/dev:server/src/content_studio/services/motion_render.py || echo FALLA
```

## 2. Contexto

El server MCP (spec 029) publica herramientas para narrar, hacer música, transcribir y esperar trabajos (`mcp_server/catalog.py`, `TOOLS`). Tras 048–051, motion se usa por CLI y por la app, pero no por MCP.

### Hallazgos de la exploración

- **Una herramienta es una entrada en `TOOLS`** con nombre, título, descripción en inglés y esquemas; su armado de `params` va en `mcp_server/tools.py`; la lista es cerrada en `test_catalog.py` (`EXPECTED`), que también fija cuáles son `read_only`.
- **`studio_capabilities` ya lista `job_kinds`**: `motion.render` y `motion.still` aparecen solos al estar en `SERVICES`.
- **`JOB` ya trae `outputs` con `path` y `media`**: el MP4 sale ahí sin cambios.

## 3. Solución

- **D-1: dos herramientas** — listar y renderizar es lo que un asistente necesita para armar un video; `analyze` trabaja con archivos de referencia y se usa desde la skill. Se descarta publicar también `motion.still` (el asistente no ve imágenes por MCP de forma uniforme).
- **D-2: encolar y devolver** — mismo patrón que `studio_narrate` y `studio_make_music`.
- **D-3: verificación integral por MCP** — es la cadena más larga y la que usa un asistente; la UI ya tiene su `app-check` en 051.

## 4. Fuera de alcance

- Storyboards con el LLM local: [02-next/12-motion-storyboard-llm](../../../process/02-next/12-motion-storyboard-llm.md).
- Publicar en redes: [02-next/02-publicar-en-redes](../../../process/02-next/02-publicar-en-redes.md).

## 5. Criterios de aceptación

- **AC-1**: WHEN se lee `mcp_server.catalog.TOOLS` THEN incluye `studio_motion_compositions` (`read_only`, sin entrada, salida con `compositions`) y `studio_render_motion` (entrada: `composition` obligatoria, `format`, `props` objeto, `narration_path`, `words_path`, `music_path`, `music_volume`; salida `JOB`), con descripciones en inglés.
- **AC-2**: WHEN se llama `studio_render_motion` THEN `tools.py` arma `{"kind": "motion.render", "params": {"composition", "format", "props", "narration", "words", "music", "music_volume"}}` omitiendo lo que no vino, y un error de `validate` vuelve como error de la herramienta con su código.
- **AC-3**: WHEN un cliente MCP corre la cadena `studio_narrate` → `studio_make_music` → `studio_transcribe` → `studio_render_motion` (`violet-night-narrated`, 9:16) → `studio_wait_job` THEN el MP4 cumple AC-6 de la spec 050 (duración, -14 ±1 LUFS, pico ≤ -1 dBTP, sin cortes) y la hoja de contacto muestra subtítulos y beats.

## 6. Debe sonar / no debe sonar

| Salida | Debe | No debe |
| :--- | :--- | :--- |
| MP4 de la cadena integral | lo mismo que 050 §6 | lo mismo que 050 §6 |
