# Lo siguiente

Una tarea por archivo, `NN-<slug>.md`, con la prioridad en el número (01 es lo próximo). Al redactar su spec, la tarea sale de aquí en el mismo PR. `03-later/` usa la misma plantilla para lo de largo plazo.

| Tarea | Qué |
| :--- | :--- |
| [01-pulido-tras-la-auditoria](01-pulido-tras-la-auditoria.md) | Bugs menores, tests intermitentes, contraste y funciones diferidas de las specs 003 a 039 |
| [02-publicar-en-redes](02-publicar-en-redes.md) | Conectar cuentas con OAuth y publicar, medir, importar y comentar en YouTube, TikTok, Meta, LinkedIn y X |
| [03-llm-cuota-visible](03-llm-cuota-visible.md) | Mostrar cuánto queda de la cuota de Claude y Codex en Ajustes y en la cola |
| [04-chatgpt-varias-cuentas](04-chatgpt-varias-cuentas.md) | Elegir entre varias cuentas de ChatGPT con Sign in with ChatGPT |
| [05-musica-loop](05-musica-loop.md) | Cortar en compás entero y repetir sin salto |
| [06-diffrhythm-instrumental](06-diffrhythm-instrumental.md) | Segundo motor instrumental medido |
| [07-referencia-limpia-ab](07-referencia-limpia-ab.md) | Medir si limpiar la referencia ayuda |
| [08-doblaje-en-pt](08-doblaje-en-pt.md) | Misma voz en otro idioma |
| [09-motores-tts-nuevos](09-motores-tts-nuevos.md) | Medir dos motores TTS nuevos |
| [10-worker-persistente](10-worker-persistente.md) | Proceso por motor que no recarga el modelo |
| [11-motion-mas-temas](11-motion-mas-temas.md) | Las otras siete familias de motion y el resto de componentes de violet-night |
| [12-motion-storyboard-llm](12-motion-storyboard-llm.md) | El LLM local propone los beats de un video de motion |
| [13-motion-overlays-editor](13-motion-overlays-editor.md) | Piezas de motion con alfa como capa del Editor |
| [14-motion-player](14-motion-player.md) | Vista previa en movimiento de motion en la app |

## Plantilla

```markdown
---
prioridad: NN
estado: PEN
---

# <Título>

- **Objetivo**: qué cambia para el usuario.
- **Alcance**: qué entra y qué no.
- **Qué lo habilita hoy**: código, modelos o datos que ya existen.
- **Dependencias**: otras tareas o specs.
- **Preguntas abiertas**: lo que hay que decidir antes de la spec.
```
