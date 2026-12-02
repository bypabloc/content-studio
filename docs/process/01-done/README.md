# Módulos implementados

Una ficha por módulo funcional, de hasta 40 líneas, con front-matter `modulo` y `actualizada` y las secciones «Qué resuelve», «Qué hace hoy», «Dónde vive» e «Historial». La actualiza el último commit de cada spec funcional que lo toca.

| Módulo | Qué resuelve | Ficha |
| :--- | :--- | :--- |
| Narración | Voz en off en español neutro clonando una voz de referencia | [narration.md](narration.md) |
| Música | Música de fondo instrumental por estilo | [music.md](music.md) |
| Voces y grabación | Perfiles propios grabados o importados y catálogo de voces libres por estilo | [voices.md](voices.md) |
| Servidor | API local y cola de trabajos, con el CLI `studio` | [server.md](server.md) |
| Integraciones | Asistentes y agentes locales por MCP (stdio) que piden narraciones, música y conversiones sin abrir la app | [integrations.md](integrations.md) |
| Cliente | Ventana de escritorio: shell, cola, tema, selectores y ajustes | [client.md](client.md) |
| Motores y almacenamiento | Instalación de motores con recetas y carpetas elegibles | [engines.md](engines.md) |
| Subtítulos | Subtítulos desde archivo, limpiador, narración o SRT/VTT, con editor, quemado y traducción | [subtitles.md](subtitles.md) |
| Transcripción | Transcribir un audio o video con faster-whisper; con «Identificar hablantes», texto por hablante con nombres, exportar TXT y crear subtítulos | [transcription.md](transcription.md) |
| Convertir y normalizar | Conversión de audio y video, presets de redes, GIF y normalizar la sonoridad (dos pasadas), con su A/B | [convert.md](convert.md) |
| Recortar, unir y dividir | Recortes, uniones con fundido cruzado y divisiones de audio y video, por CLI y API | [edit.md](edit.md) |
| Mezcla | Música bajo la voz con ducking, LUFS final y video opcional | [mix.md](mix.md) |
| Editor | Edición no destructiva de audio con proyectos, pistas, marcadores, grabación y exportación | [editor.md](editor.md) |
| Biblioteca | Salidas y carpetas vigiladas con búsqueda, etiquetas, proyectos, acciones y espacio | [library.md](library.md) |
| Motion graphics | Videos de motion graphics con Remotion y el tema violet-night, en 9:16, 4:5, 1:1 y 16:9 | [motion.md](motion.md) |
| Asistente | Sugerencias con un LLM local para el guion, los subtítulos, la música y la publicación | [llm.md](llm.md) |
| Instalador | Instalador NSIS por usuario, primer arranque con uv y actualizaciones desde Releases | [installer.md](installer.md) |

## Plantilla

```markdown
---
modulo: <nombre>
actualizada: YYYY-MM-DD
---

# <Módulo>

## Qué resuelve
## Qué hace hoy
## Dónde vive
## Historial
- YYYY-MM-DD: <cambio> (spec <NN>, PR #<n>)
```
