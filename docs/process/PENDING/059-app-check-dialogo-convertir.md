# 059: `pickPaths` no interceptó el diálogo de Convertir en app-check

- **Qué pasó**: el 2026-12-02, en el primer intento del escenario `059-asistente`, `pickPaths` (`tests/e2e/app-check/support/tauri.ts`) no respondió el diálogo de «Elegir archivos» en Convertir. Se abrió el selector nativo de Windows y el trabajo convirtió un archivo real de la carpeta Descargas del usuario. El original solo se leyó; el MP3 quedó en la carpeta temporal de la corrida (`tmp/app-check/<run>/out/`).
- **Qué se hizo**: el escenario ya no usa Convertir; el diagnóstico de un trabajo con error queda cubierto por el e2e `queue/happy-job-diagnose` y por `studio llm diagnose` con proveedores reales.
- **Cómo cerrarla**: averiguar por qué `window.chrome.webview` no estaba al llamar a `pickPaths` en esa sección (¿se llamó antes de que la página terminara de montar?), corregir el helper o el escenario, y volver a sumar a `059-asistente` un trabajo con error y su diagnóstico.
