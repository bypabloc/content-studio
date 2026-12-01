# 040: detalles visuales que quedaron fuera de la identidad

- **Qué**: (1) las formas de onda leen sus colores al montarse: si cambias el tema con una onda abierta, conserva los del tema anterior hasta que se vuelve a montar; (2) Mica de Windows 11 como fondo de la ventana (sin verificar cómo se activa desde Tauri 2); (3) la dependencia `geist` de `client/package.json` ya no tiene uso (antes tampoco se importaba); (4) en las capturas con datos simulados: el texto del interruptor «Cortar el silencio…» del limpiador se parte en cuatro líneas en su columna, y Motores muestra «undefined B» (dato del mock, no de la identidad).
- **Por qué no se hizo**: fuera de alcance de la spec 040 (cambiar tokens y componentes, no flujos).
- **Cuándo**: cuando se toque cada pantalla.
- **Quién**: agente.
- **Qué la cierra**: un arreglo por punto o descartarlo aquí.
