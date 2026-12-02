---
prioridad: 14
estado: PEN
---

# Vista previa en movimiento de motion

- **Objetivo**: ver la animación en la app antes de renderizar, no solo cuadros fijos.
- **Alcance**: evaluar `@remotion/player` dentro de WebView2 (Tauri) con el bundle del tema servido por el server, sin incluir Remotion en el instalador; o un render rápido a baja escala (`scale 0.4`, sin audio) en la cola.
- **Qué lo habilita hoy**: los cuadros fijos y la caché del bundle de la spec 051.
- **Dependencias**: spec 051.
- **Preguntas abiertas**: ¿cabe la licencia de Remotion si el Player se sirve desde el motor instalado y no desde el instalador?
