---
prioridad: 06
estado: PEN
---

# Probar DiffRhythm en modo instrumental

- **Objetivo**: tener un segundo motor de música que no cante, si HeartMuLa se retira.
- **Alcance**: receta de prueba, 10 pistas de 60 s con la voz medida por demucs, VRAM pico y tiempo por pista. Fuera: registrarlo en la app antes de medirlo.
- **Qué lo habilita hoy**: `music/engines/` (Factory Method con dos motores) y `music/evaluation.py`. Investigación: [musica-instrumental](../../research/musica-instrumental/README.md) §1.
- **Dependencias**: la decisión sobre HeartMuLa ([WARNING](../WARNING/heartmula-canta.md)).
- **Preguntas abiertas**: DiffRhythm pide Python 3.10 y el piso de los motores es 3.11: ¿se baja el piso para una receta o se prueba con 3.11?
