# 058: probar varias cuentas de ChatGPT con una segunda cuenta real

- **Qué falta**: iniciar sesión con una segunda cuenta de ChatGPT («Agregar otra cuenta» en Ajustes > Asistente) y comprobar que la primera queda guardada, que «Usar …» la vuelve a activar sin otro login y que una tarea con `--provider chatgpt` usa la activa.
- **Por qué quedó**: el login es en el navegador del usuario y hace falta una segunda cuenta suya; con el servidor OAuth falso pasan las pruebas de `store` y de las rutas.
- **Cómo cerrarla**: hacer el recorrido de arriba y borrar esta ficha y su fila.
