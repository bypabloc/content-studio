# 047: el tramo sugerido puede quedar con más silencio inicial que el que pide el chequeo

- **Qué**: en la corrida real del 2026-12-01, el primer tramo sugerido de una narración de 22,9 s midió 0,69 s de silencio inicial, y el chequeo pide de 0,2 a 0,6 s (`edges`). `span_suggest` pone 0,3 s antes de la primera palabra, pero los tiempos de palabra de whisper se adelantan unas décimas al habla real.
- **Por qué no se hizo**: la toma igual se importa, se transcribe y sirve de referencia. El chequeo avisa `edges` y el usuario puede mover el tramo en la onda.
- **Cuándo**: si el aviso aparece seguido con audio real.
- **Quién**: agente.
- **Qué la cierra**: ajustar el inicio y el fin del tramo al silencio real (`ffmpeg.silences` del tramo) y un test con un WAV sintético cuyo habla empieza después de la palabra de whisper.
