---
prioridad: 07
estado: PEN
---

# A/B de la referencia limpiada con DeepFilterNet3

- **Objetivo**: saber si limpiar el ruido de la voz de referencia mejora o empeora el clon.
- **Alcance**: la misma toma cruda y limpia, clonada con Qwen3-TTS y VoxCPM2, comparada por parecido (WavLM-SV), WER y escucha. Solo si mejora, un interruptor «Limpiar el ruido» al importar.
- **Qué lo habilita hoy**: el chequeo de tomas (`services/voice_check.py`) y la puntuación de tomas. Investigación: [narracion-clonacion](../../research/narracion-clonacion/README.md) §3.
- **Dependencias**: la spec de puntuación de tomas (parecido de voz).
- **Preguntas abiertas**: ninguna.
