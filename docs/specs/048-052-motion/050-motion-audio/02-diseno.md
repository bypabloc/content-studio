# Spec 050: diseño

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `050-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-050/` o `tmp/spec-050/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Flujo

```mermaid
flowchart LR
    N["studio narration tts → narración.wav"] --> T["transcribe → words.json"]
    M["studio music → música.wav"]
    N & T & M --> R["studio motion render --composition violet-night-narrated --narration --words --music [AC-3]"]
    R --> K["track.captions y track.beats [AC-1, AC-2]"]
    K --> P["props + public/media/ [AC-4]"]
    P --> V["render.mjs → MP4"]
    V --> Z["media.normalize youtube → -14 LUFS [AC-6]"]
```

## 2. CLI

| Superficie | Entrada | Salida | Errores |
| :--- | :--- | :--- | :--- |
| `uv run studio motion render --composition violet-night-narrated --narration N.wav --words words.json [--music M.wav] [--music-volume 0.18] [--props p.json]` | flags nuevos `--narration`, `--words`, `--music`, `--music-volume` | `out/motion/<AAAA-MM-DD>-<id>-violet-night-narrated/` | exit 2 con los códigos de AC-3 |

## 3. Datos

Props que inyecta `render_main` (además de las del usuario):

```json
{
  "format": "9x16",
  "durationInFrames": 1245,
  "audio": {"narration": "media/narration.wav", "music": "media/music.wav", "musicVolume": 0.18},
  "captions": [{"at": 12, "until": 41, "text": "Así se hace *motion*"}],
  "beats": [{"at": 12, "until": 300, "component": "Headline", "props": {"text": "Del audio al _video_"}}]
}
```

Props del usuario (esquema zod en `Root.tsx`): `kicker`, `title`, `keywords: string[]`, `signature` (obligatoria si hay cierre) y `beats: {word?: number, text?: string, component: "Headline" | "Counter" | "StatCard" | "NoteCard" | "LineIcon" | "Stamp" | "Phone", props: object}[]`.

## 4. Diseño por módulo

- `server/src/content_studio/motion/track.py`: `words(payload) -> list[dict]` (aplana `segments[].words`), `captions(words, fps, keywords)`, `beats(words, beats, fps, end_frame)`, `normal(texto)` (minúsculas y sin tildes con `unicodedata`).
- `services/motion_render.py`: `validate` suma AC-3 cuando la entrada del catálogo tiene `requires`; `build_command` pasa `--narration`, `--words`, `--music` y `--music-volume`.
- `motion/render_main.py`: copia, `track`, props, render y `normalize.normalize(render, final, target=normalize.target_lufs('youtube'))`; el MP4 sin normalizar no queda en la carpeta.
- `server/motion/src/compositions/VioletNightNarrated.tsx`: `Stage` + `Background`; intro con `Kicker` y `Headline` hasta el primer beat; cada beat en su `Shot` (entrada por foco, salida por paneo) con el componente pedido; `Caption` con `captions`; `<Audio>` de la narración y de la música con `volume` por cuadro (fundidos de 30 cuadros); SFX: `pan` en cada cambio de beat y `pop` al entrar cada componente; `Signature` en el último 1,5 s si viene.
- `Root.tsx` y `catalog.json`: entrada `violet-night-narrated` con `requires` y `calculateMetadata` que lee `durationInFrames`.

## 5. Textos

| Clave en `messages/{es,en,pt}.json` | Texto en es |
| :--- | :--- |
| `error.missing_motion_audio` | La composición {composition} necesita {missing}. |
| `error.invalid_words_file` | El archivo {path} no tiene palabras con tiempos (usa el JSON de Transcripción). |
| `error.invalid_music_volume` | El volumen de la música va de 0 a 1. |
| `error.beat_word_not_found` | No aparece «{text}» en la narración. |
