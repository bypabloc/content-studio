# Spec 047: diseño

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../process/WARNING/README.md) (ficha `047-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-047/` o `tmp/spec-047/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## Flujo

| Antes | Después |
| :--- | :--- |
| Importar: archivo → tramo a mano → estilo → permiso → `voice.check` compara con el kit (falla `text`) | Importar: archivo → «Sugerir tramos» (`transcribe`) → elegir un tramo → estilo → permiso → `voice.check` con `imported` transcribe y guarda `<n>.txt` |
| Elegir: `<estilo>.txt` = guion del kit | Elegir: `<estilo>.txt` = `<n>.txt` si existe; si no, el guion del kit |

## API

`GET /voices/import/suggest?job=<id>` → `200 {spans: [{start: float, end: float, text: str, score: float}]}`. Errores: `404 job_not_found`, `409 job_not_done` (no terminado o no es `transcribe`). Los códigos se reutilizan si existen en el catálogo; si no, se agregan.

## Datos en disco

`reference/<perfil>/takes/<estilo>/<n>.txt`: lo que oyó whisper en la toma importada (UTF-8, una línea). Va con la toma a la papelera (`trash`).

## Diseño por módulo

- `narration/span_suggest.py`: `suggest(payload: dict, low=8.0, high=12.0, limit=3) -> list[dict]`. Junta las palabras de los segmentos; para cada palabra que abre (inicio del audio o tras un silencio de 0,25 s o más), extiende palabra por palabra mientras el tramo con bordes (0,3 s antes y 0,4 s después) quepa en `high`. Corta en una palabra seguida de silencio de 0,25 s o más, o que termina en `.`, `?` o `!`. Descarta pausas internas de más de 1 s y más de un hablante. Puntaje: fracción del tramo con habla × probabilidad media de las palabras. Elige sin solaparse, de mayor a menor puntaje.
- `services/voice_check.py`: `--imported`; `check_take(..., imported=False)`.
- `narration/profile_takes.py`: `choose` y `trash` con `<n>.txt`.
- `api/routes/voices_import.py`: `voice.check` con `imported: true` y la ruta `suggest`.

## Textos

| Clave | es |
| :--- | :--- |
| `voices.import.suggest` | Sugerir tramos |
| `voices.import.suggesting` | Transcribiendo el archivo para sugerir tramos… |
| `voices.import.suggest_none` | No hay tramos de 8 a 12 s con habla continua. Marca uno a mano. |
| `voices.import.suggest_error` | No se pudo transcribir el archivo. |
| `voices.import.suggested` | Tramos sugeridos |
| `voices.import.span_label` | {start}–{end} s |
