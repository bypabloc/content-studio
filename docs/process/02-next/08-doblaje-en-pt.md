---
prioridad: 08
estado: PEN
---

# Doblar una narración a inglés y portugués con la misma voz

- **Objetivo**: generar la versión en otro idioma de una narración, con la voz clonada y una duración parecida a la original.
- **Alcance**: traducir el guion con el asistente, generar con un motor multilingüe (Qwen3-TTS, CosyVoice 3, Chatterbox) y ajustar cada párrafo con `atempo` dentro de un margen. Fuera: sincronía labial.
- **Qué lo habilita hoy**: la traducción de subtítulos (`tracks.en`), el asistente (`llm/`) y `narration regenerate`. Investigación: [narracion-clonacion](../../research/narracion-clonacion/README.md) §5.
- **Dependencias**: ninguna.
- **Preguntas abiertas**: ¿qué margen de velocidad se acepta (±10 %)?
