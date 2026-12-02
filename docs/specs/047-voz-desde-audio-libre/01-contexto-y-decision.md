# Spec 047: contexto y decisión

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../process/WARNING/README.md) (ficha `047-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-047/` o `tmp/spec-047/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Precondición

No aplica.

## 2. Contexto

Hoy una voz propia se arma con una toma por estilo: grabada leyendo el guion del kit, o importada como tramo de 8 a 12 s de un audio o un video (`POST /voices/profiles/{slug}/import`). Los motores que usan la transcripción de la referencia (Qwen3-TTS, VoxCPM2, OmniVoice) clonan mejor cuanto mejor coincide con lo que se oye.

### Términos

| Término | Significado | En el código |
| :--- | :--- | :--- |
| Toma importada | Tramo de un archivo que se guarda como toma de un estilo | `api/routes/voices_import.py` (`import_span`) |
| Referencia | La toma elegida del estilo: `<estilo>.wav` y `<estilo>.txt` | `narration/profile_takes.py` (`choose`) |
| Tramo sugerido | Ventana de 8 a 12 s del archivo, con habla continua y sin pausas largas | `narration/span_suggest.py` (nuevo) |

### Hallazgos de la exploración

- **La referencia de una toma importada lleva el guion del kit.** `profile_takes.choose` siempre escribe `recording_kit.plain_text(style)` como `<estilo>.txt`. Una toma importada dice otra cosa, así que Qwen3-TTS (`narration/engines/qwen.py`, `create_voice_clone_prompt(ref_text=...)`) y VoxCPM2 (`prompt_text`) reciben un texto que no coincide con el audio.
- **El chequeo de una toma importada pide repetirla siempre.** `services/voice_check.check_take` compara lo que oye whisper con el guion del kit (`TEXT_ERRORS_MAX = 0.15`) y con la duración del estilo; una toma importada falla `text` casi siempre.
- **La transcripción con tiempos por palabra ya existe.** El trabajo `transcribe` deja `words.json` con segmentos y palabras (`transcription/transcribe_main.words_payload`); la usan Subtítulos y Mezcla.
- **La importación no sabe que la toma es importada.** `import_span` encola `voice.check` con los mismos parámetros que una grabada.

## 3. Solución

- El chequeo de una toma importada (`imported: true`) transcribe y guarda `<n>.txt`, sin compararla con el kit, y mide su duración contra el rango de importar.
- `choose` usa `<n>.txt` si existe; la referencia reemplazada vuelve a `takes/` con su `.txt`.
- `GET /voices/import/suggest?job=<id>` calcula los tramos sobre el `words.json` de un `transcribe` terminado.
- En Importar, «Sugerir tramos» transcribe el archivo y muestra hasta tres tramos; elegir uno fija el inicio y el fin.

Decisiones:

- **D-1: el chequeo transcribe la toma importada** porque ya carga whisper para comparar con el kit. Se descarta pedirle el texto al usuario, porque es justo lo que el pedido evita.
- **D-2: `<n>.txt` junto a la toma**, como `<n>.check.json`. Se descarta guardar el texto en la base: las tomas viven en disco.
- **D-3: función pura sobre `words.json`** (`span_suggest.suggest`). Se descarta un trabajo nuevo que transcriba y sugiera: `transcribe` ya hace la parte cara y la UI ya sabe esperar un trabajo.
- **D-4: rango de importar para la duración** (8 a 12 s, `MIN_SPAN` y `MAX_SPAN`). Se descarta el rango del estilo, que es el del texto del kit.

## 4. Fuera de alcance

- Limpiar el ruido de la referencia ([02-next/07](../../process/02-next/07-referencia-limpia-ab.md)).
- Puntuar las tomas por parecido de voz.
- Elegir el hablante en un archivo con varias personas: si el `words.json` trae hablantes, se descartan los tramos con más de uno.

## 5. Criterios de aceptación

- **AC-1**: GIVEN una toma importada con transcripción WHEN se elige THEN `<estilo>.txt` dice lo que se oye en la toma, no el guion del kit.
- **AC-2**: WHEN corre `voice.check` con `imported: true` THEN escribe `takes/<estilo>/<n>.txt` con lo que oyó whisper, no da `text` como razón y mide la duración contra 8 a 12 s.
- **AC-3**: WHEN se elige una toma sin `<n>.txt` THEN `<estilo>.txt` es el guion del kit (como hoy); la referencia reemplazada pasa a `takes/` con su `.txt`.
- **AC-4**: GIVEN un `words.json` WHEN se piden sugerencias THEN cada tramo dura de 8 a 12 s (con los bordes), empieza y termina entre palabras, no tiene pausas internas de más de 1 s ni más de un hablante, no se solapa con otro, y vienen a lo sumo 3 ordenados por puntaje.
- **AC-5**: WHEN `GET /voices/import/suggest?job=<id>` de un `transcribe` terminado THEN responde `{spans: [{start, end, text, score}]}`; con un trabajo inexistente, 404; sin terminar o de otro tipo, 409.
- **AC-6**: GIVEN un archivo elegido en Importar WHEN se pulsa «Sugerir tramos» y termina la transcripción THEN se ven los tramos con su texto, y elegir uno fija el inicio y el fin.

## 6. Debe sonar / no debe sonar

| Salida | Debe | No debe |
| :--- | :--- | :--- |
| Narración con Qwen3-TTS desde la toma importada del perfil `spec-047` | La voz de la referencia, el texto pedido completo (WER de la evaluación bajo 0,15) | Palabras de la referencia filtradas en la salida (señal de un `ref_text` que no coincide) |
