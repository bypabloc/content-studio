---
prioridad: 12
estado: PEN
---

# Storyboard de motion con el LLM local

- **Objetivo**: que el asistente proponga las escenas y los beats de un video a partir del guion, con los componentes del tema.
- **Alcance**: una tarea `llm.motion_storyboard` que recibe guion y tema y devuelve `beats` válidos contra el esquema del catálogo; el usuario los revisa antes de renderizar. Fuera: generar componentes nuevos.
- **Qué lo habilita hoy**: `studio llm` y `services/llm_task.py` (tareas del asistente), el esquema JSON de `catalog.json` (048) y `track.beats` (050).
- **Dependencias**: specs 050 y 051.
- **Preguntas abiertas**: ¿basta Gemma 4 E4B para respetar el esquema o hace falta Qwen3.5-9B?
