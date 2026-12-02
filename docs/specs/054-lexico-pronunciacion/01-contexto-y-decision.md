# Spec 054: contexto y decisión

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../process/WARNING/README.md) (ficha `054-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-054/` o `tmp/spec-054/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Precondición

No aplica.

## 2. Contexto

El guion llega al motor con la normalización de `narration/text/` (`translate`, por motor). Para que un motor lea bien «SQL» o «Kubernetes», hoy hay que escribir la lectura en cada guion, y el subtítulo que sale de la narración muestra esa lectura en vez de la palabra.

### Términos

| Término | Significado | En el código |
| :--- | :--- | :--- |
| Léxico | Pares palabra → lectura del usuario | ajuste `narration.lexicon`, `narration/lexicon.py` (nuevo) |
| `spoken` | El texto de un segmento con el léxico aplicado | `segments` de `script.json` |

### Hallazgos de la exploración

- **El texto pasa por un solo punto antes del motor**: `blocks.prepare_blocks` llama a `translate(b['text'], motor)`. Lo usan `pipeline.narrate` y `takes.regenerate_take`.
- **La evaluación compara contra `b['text']`** (`evaluation/review.review`): si el motor dice la lectura, whisper la oye y la compara con la palabra escrita.
- **Los servicios ya pueden completar los parámetros antes de encolar** (`prepare(conn, params)`, `jobs/queue.py`), y el CLI encola por el mismo camino.
- **No hay un léxico ni fonemas** en ningún motor (investigación §4).

## 3. Solución

- `narration/lexicon.apply(text, entries)`, puro.
- `services/narration.prepare` suma `lexicon` desde el ajuste; `build_command` lo pasa con `--lexicon <json>`.
- `pipeline.narrate` guarda `spoken` en cada segmento; `prepare_blocks` y `review` lo usan.
- Ajustes > «Pronunciación»: agregar, editar y quitar pares.

Decisiones:

- **D-1: un ajuste global**, porque una sigla se lee igual en todos los guiones. Se descarta un léxico por perfil de voz: ningún AC lo pide.
- **D-2: el léxico en los parámetros del trabajo**, así se puede reproducir. Se descarta leer el ajuste desde el venv del motor: `params.json` no diría con qué léxico se generó.
- **D-3: `spoken` aparte de `text`**, porque los subtítulos y la UI muestran la palabra escrita.
- **D-4: palabra completa, sin distinguir mayúsculas, la más larga primero y fuera de `[...]`**, para no romper las marcas del guion ni cambiar partes de otras palabras.

## 4. Fuera de alcance

- Fonemas o IPA por motor.
- Un léxico por voz o por idioma.
- Importar o exportar el léxico.

## 5. Criterios de aceptación

- **AC-1**: WHEN se aplica `{'SQL': 'ese cu ele'}` a «Usa SQL y sql.» THEN queda «Usa ese cu ele y ese cu ele.»; «SQLite» no cambia; una marca `[pausa: 1]` no cambia; con dos entradas que se pisan, gana la más larga.
- **AC-2**: GIVEN el ajuste `narration.lexicon` WHEN se encola una narración THEN sus parámetros llevan `lexicon` y el comando lleva `--lexicon` con ese JSON; sin ajuste, ninguno de los dos.
- **AC-3**: WHEN se narra con léxico THEN el motor recibe la lectura (`send`) y `script.json` guarda `text` original y `spoken`.
- **AC-4**: WHEN se evalúa una narración con léxico THEN lo que oye whisper se compara con `text` y con `spoken`, y vale la que coincide mejor (medido el 2026-12-01: whisper oyó «ese cu ele y cubernetis» y escribió «SQL y Kubernetes»).
- **AC-5**: GIVEN Ajustes WHEN se agrega «SQL» → «ese cu ele» y se quita otra entrada THEN el ajuste `narration.lexicon` queda con esos pares.

## 6. Debe sonar / no debe sonar

| Salida | Debe | No debe |
| :--- | :--- | :--- |
| `studio narration tts --model qwen-1.7b --text "Hoy vemos SQL y Kubernetes." --evaluate` con el léxico | Leer «ese cu ele» y «cubernetis», `--evaluate` sin errores | Deletrear raro o leer las siglas en inglés |
