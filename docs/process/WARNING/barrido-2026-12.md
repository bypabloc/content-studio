# Barrido de PENDING y WARNING (2026-12-01): decisiones del agente

- **Contexto**: el usuario pidió cerrar lo que el agente pudiera de `PENDING/` y `WARNING/` con la decisión más racional, y publicar en `main`. Esta ficha reúne lo que el agente decidió solo.
- **Elegida**:
  - *040, ondas y tema*: `shared/theme/useWaveTheme.ts` observa la clase de `<html>` y repinta con `setOptions` las cuatro ondas (reproductor, limpiador, tramo de la grabación y hablantes), sin recrearlas.
  - *040, Mica*: descartada. En Tauri 2 exige una ventana transparente y fondos translúcidos en toda la UI, que chocan con el grafito sólido de «Señal», y no existe en Windows 10.
  - *040, `geist`*: quitada de `client/package.json`; arrastraba `next` y `sharp` al lock sin uso.
  - *040, interruptor «Cortar el silencio…»*: pasa a su propia línea, debajo de los campos (formulario y revisión del limpiador).
  - *040, «undefined B» en Motores*: sin cambio. `size_bytes` es obligatorio en la API (`schema.d.ts`) y está en todos los mocks versionados; lo producía el script ad hoc de capturas.
  - *040, regresión visual con `toHaveScreenshot`*: descartada. Las referencias dependen del sistema y la CI de PR ajenos corre en Linux; cada cambio visual a propósito obligaría a regenerarlas y el pre-push fallaría por diferencias de antialiasing. La identidad ya la cuidan `raw-colors.test.ts`, los tokens y `app-check` con capturas.
  - *016, LUFS de la mezcla*: opción 1 de la ficha (limitador iterado), sin cambiar AC-3. `normalize.limited` sube la ganancia y limita los picos a 192 kHz, midiendo hasta cuatro vueltas; `mix/render` lo usa solo si la normalización lineal deja la mezcla fuera de ±0,5 LU o sobre el techo. Una mezcla real (voz VoxCPM2 + ACE-Step lofi) pasó de -14,6/-14,8 a -14,1/-14,2 LUFS con TP -1,5, y el espectrograma no muestra cortes ni saturación. Para escuchar: `out/mix/2026-12-01-lufs-limitador/`.
  - *HeartMuLa canta*: opción (c), un aviso «puede cantar» en el selector, tras medir tres prompts más con demucs. Quitar el motor queda como recomendación en [heartmula-canta](heartmula-canta.md).
- **Descartadas**: las alternativas de cada punto, arriba; en la 016, aceptar ±1,5 LU (deja el objetivo sin cumplir) y dejarlo igual.
- **Cómo revertir**: `git revert` del merge de cada rama (`fix/040-detalles`, `fix/lufs-mezcla`).
- **Cómo comprobarla**: cambiar el tema con una onda abierta en la app (`python -m devtools app-check run`) y ver que se repinta; el resto, en el diff.
