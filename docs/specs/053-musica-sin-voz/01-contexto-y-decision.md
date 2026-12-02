# Spec 053: contexto y decisión

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../process/WARNING/README.md) (ficha `053-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-053/` o `tmp/spec-053/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Precondición

No aplica.

## 2. Contexto

`studio music` mide con demucs cuánta voz tiene cada pista (`--evaluate`, voz relativa a la mezcla; el límite es -25 dB) y puede regenerar las que cantan (`--retries`). Solo funciona en el venv de ACE-Step, y si después de los reintentos sigue habiendo voz, el trabajo falla.

### Términos

| Término | Significado | En el código |
| :--- | :--- | :--- |
| Voz relativa | RMS del stem `vocals` de htdemucs frente a la mezcla, en dB | `music/evaluation.py` (`voice_relative_db`) |
| Stem sin voz | Suma de los stems `drums`, `bass` y `other` | `music/evaluation.py` (nuevo) |

### Hallazgos de la exploración

- **HeartMuLa canta con cualquier prompt.** Medido el 2026-12-01: de -1,2 a -11,2 dB de voz con cinco prompts ([WARNING](../../process/WARNING/heartmula-canta.md)).
- **`--evaluate` solo existe con ACE-Step.** `music_main.main` lo rechaza si `spec.evaluates` es falso; HeartMuLa no tiene demucs en su receta (`engines/recipes/heartmula.json`).
- **Con voz tras los reintentos, el trabajo falla** (`sys.exit('Still with voice after retries: …')`) y no entrega nada.
- **La app ya pide la evaluación por defecto** (`MusicPage.tsx`, `evaluate` en `true`).

## 3. Solución

- `evaluation.guard(outputs, regenerate, retries, measure, strip)`: mide, regenera hasta `retries` veces, quita la voz de lo que siga cantando y vuelve a medir. Devuelve (con voz, sin voz por demucs).
- `evaluation.remove_voice(paths)`: reemplaza cada pista por su stem sin voz, con la misma frecuencia, canales y duración.
- `write_manifest(..., removed)` y `vocals_removed` en cada fila; el aviso en «Comparar».
- La receta de HeartMuLa con demucs, y `evaluates=True`.

Decisiones:

- **D-1: el stem sin voz como último recurso**, porque entrega una pista instrumental en vez de nada. Se descartan fallar el trabajo (lo de hoy) y quitar HeartMuLa (lo decide el usuario en la WARNING).
- **D-2: un campo nuevo, `vocals_removed`**, porque `warning` ya es `music_short` y una pista puede tener las dos cosas.
- **D-3: demucs en la receta de HeartMuLa**, con las mismas versiones que en ACE-Step. Se descarta usar el venv de ACE-Step desde HeartMuLa: acopla dos motores y exige tener los dos instalados.
- **D-4: `guard` con las acciones inyectadas**, para probar la orquestación sin GPU.

## 4. Fuera de alcance

- Quitar HeartMuLa del registro (WARNING [heartmula-canta](../../process/WARNING/heartmula-canta.md)).
- Un separador mejor que htdemucs (BS-RoFormer).
- Loops sin corte ([02-next/05](../../process/02-next/05-musica-loop.md)).

## 5. Criterios de aceptación

- **AC-1**: GIVEN una pista que sigue con voz tras los reintentos WHEN termina la evaluación THEN se reemplaza por su stem sin voz, se vuelve a medir y, si queda bajo -25 dB, el trabajo termina bien.
- **AC-2**: WHEN una pista queda limpia al medirla (o al regenerarla) THEN no se le quita nada; WHEN sigue con voz aun sin el stem THEN el trabajo falla como hoy.
- **AC-3**: WHEN se quitó la voz de una pista THEN su fila de `tracks.json` dice `vocals_removed: true` y «Comparar» muestra el aviso.
- **AC-4**: `MODELS['heartmula'].evaluates` es verdadero y su receta trae demucs 4.1.0 y sus dependencias.

## 6. Debe sonar / no debe sonar

| Salida | Debe | No debe |
| :--- | :--- | :--- |
| `studio music --model heartmula --style lofi-chill --duration 30 --evaluate` | 30 s (±10 ms), instrumental, voz medida bajo -25 dB | Voz o letra audibles, cortes, silencios en el medio |
