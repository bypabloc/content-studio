# Spec 050: contexto y decisión

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `050-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-050/` o `tmp/spec-050/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Precondición

```bash
git log origin/dev --merges --oneline | grep -q 'feature/048-motion-base' || echo FALLA
git cat-file -e origin/dev:server/src/content_studio/motion/render_main.py || echo FALLA
```

## 2. Contexto

Tras la spec 048, `motion.render` produce video con SFX y nada más: en el caso de la guía, una mezcla así quedó en ~-19 LUFS, lejos de los -14 de YouTube. content-studio ya narra con voz clonada (`studio narration tts`), hace música instrumental (`studio music`), transcribe con tiempos por palabra (`transcribe`) y normaliza (`studio normalize`). Falta unirlos en una composición.

### Hallazgos de la exploración

- **`words.json` trae tiempos por palabra.** `server/src/content_studio/transcription/transcribe_main.py` (`words_payload`): `segments[].words[]` con `start`, `end`, `word` y `probability`; `duration` en la raíz.
- **La normalización copia el video.** `media/normalize.py` (`normalize`, `TARGETS['youtube'] = -14.0`): solo reprocesa el audio (`-c:v copy`) y tiene en cuenta que AAC sube el pico.
- **Un servicio puede elegir su recurso por parámetros.** `jobs/queue.py` usa `service.resource(params)` si existe (spec 042); aquí no hace falta porque no se transcribe dentro (D-2).
- **Medido en la guía:** solo SFX dio ~-19 LUFS; con una base continua, de -12 a -15 LUFS.

## 3. Solución

- `motion/track.py`: subtítulos por fragmentos y beats anclados a palabras, desde `words.json`.
- `motion.render` acepta `narration`, `words`, `music` y `music_volume`; `render_main` copia los medios, inyecta `captions`, `beats`, `audio` y `durationInFrames`, renderiza y normaliza.
- Composición `violet-night-narrated`.

- **D-1: pista en Python** — testeable con pytest y sin Node; la composición queda tonta. Se descarta `createTikTokStyleCaptions` de `@remotion/captions` porque dejaría la lógica sin pruebas en este repo.
- **D-2: `--words` obligatorio** — el trabajo no carga modelos y no compite por la GPU; quien orquesta (CLI, MCP o la UI de 051) encadena `transcribe` antes. Se descarta transcribir dentro (convertiría un trabajo de CPU en uno de GPU a mitad de camino).
- **D-3: `media.normalize`** — ya existe y maneja el pico de AAC. Se descarta normalizar en Remotion (no tiene medición de LUFS).
- **D-4: volumen fijo** — con narración clara a -14 LUFS, la música a 0,18 (≈ -15 dB) queda de fondo. Se descarta ducking por palabra (más código; se revisa con la escucha).
- **D-5: copia a `public/media/`** — `staticFile` es la forma soportada; las rutas absolutas de Windows no sirven en Chrome headless.
- **D-6: `requires` en el catálogo** — el catálogo ya es la fuente de `validate` (048, D-9).

## 4. Fuera de alcance

- Transcribir o narrar dentro de `motion.render` (D-2).
- Ducking, ecualización o compresión de la mezcla.
- Elegir los beats con el LLM local: [02-next/12-motion-storyboard-llm](../../../process/02-next/12-motion-storyboard-llm.md).
- Subtítulos de colores por hablante (diarización).

## 5. Criterios de aceptación

- **AC-1**: WHEN `track.captions(words, fps=30, keywords=["remotion"])` recibe un `words.json` THEN devuelve fragmentos de hasta 3 palabras, 28 caracteres o 1,2 s, que se cortan después de `. , ; : ? !`, con `at` en el cuadro de la primera palabra y `until` en el de la última, y la palabra clave entre asteriscos; ningún fragmento se superpone con el siguiente.
- **AC-2**: WHEN `track.beats(words, beats, fps)` recibe beats con `word` (índice) o `text` (primera aparición, sin mayúsculas ni tildes) THEN cada beat tiene `at` en el cuadro de esa palabra y `until` en el `at` del siguiente (o el final); un `text` que no aparece da `beat_word_not_found`.
- **AC-3**: WHEN `motion_render.validate` recibe `violet-night-narrated` sin `narration` o sin `words`, con un archivo que no existe, un `words.json` sin `segments[].words` o `music_volume` fuera de 0–1 THEN devuelve `missing_motion_audio`, `input_not_found`, `invalid_words_file` o `invalid_music_volume`.
- **AC-4**: Given parámetros válidos When corre `render_main` (Node y normalize simulados) THEN copia los medios a `public/media/`, escribe en las props `captions`, `beats`, `audio` y `durationInFrames` = duración de la narración + 1,5 s a 30 fps, y normaliza el MP4 al preset `youtube` antes de escribir `result.json`.
- **AC-5**: WHEN se lee `catalog.json` THEN `violet-night-narrated` existe con `requires: ["narration", "words"]`, formatos `9x16`, `4x5` y `1x1`, y en sus props `kicker`, `title`, `keywords`, `beats` y `signature`.
- **AC-6**: WHEN se corre la cadena real (narración → música → transcripción → `motion render`) THEN el MP4 dura la narración + 1,5 s ±0,1 s, mide -14 ±1 LUFS integrados con pico ≤ -1 dBTP, el espectrograma no muestra cortes ni silencios inesperados, y la hoja de contacto muestra los subtítulos y los beats.

## 6. Debe sonar / no debe sonar

| Salida | Debe | No debe |
| :--- | :--- | :--- |
| `out/motion/…-violet-night-narrated/violet-night-narrated-9x16.mp4` | voz clara por encima de la música; música instrumental de fondo con fundidos de 1 s; SFX audibles y por debajo de la voz; -14 ±1 LUFS; pico ≤ -1 dBTP; duración = narración + 1,5 s | voz en la música, clipping, la música tapando la voz, cortes o silencios inesperados, subtítulos desfasados más de 2 cuadros |
