# 059: la lista de conversaciones del chat se lee floja en oscuro

- **Qué se vio**: en la captura de app-check del 2026-12-02 (`assistant-chat-claude-dark`), el título de la conversación elegida, las etiquetas «Tú» y «Asistente» y «Enviar» deshabilitado quedan en gris tenue sobre gris. Además, el título largo de una conversación ocupa tres líneas en la lista en vez de cortarse en una.
- **Cómo cerrarla**: revisar el contraste de `UIButton` `ghost`/`secondary` y de `UIText` `caption` en oscuro dentro de `client/src/features/chat/` (sin colores sueltos: tokens de `tokens.css`), cortar el título en una línea y repetir `python -m devtools app-check run --scenario=059-asistente`.
