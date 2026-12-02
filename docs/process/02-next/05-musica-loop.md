---
prioridad: 05
estado: PEN
---

# Música que hace loop sin corte

- **Objetivo**: que una pista de fondo se repita sin salto audible, para videos más largos que la pista.
- **Alcance**: cortar la pista en un compás entero con el BPM y el compás del preset (`4 × 60 / BPM` s en 4/4) y un fundido de 50 a 100 ms; con texto libre, `--bpm` ya es obligatorio. Fuera: detectar beats con `beat_this` salvo que el corte por BPM no alcance.
- **Qué lo habilita hoy**: `music/duration.py` (duración exacta), `music/styles.py` (BPM y compás de los 126 presets) y la Mezcla, que ya alarga la música. Investigación: [musica-instrumental](../../research/musica-instrumental/README.md) §3.
- **Dependencias**: ninguna.
- **Preguntas abiertas**: ¿el loop es una opción de Música o de la Mezcla al alargar?
