# e2e intermitentes con 6 workers: enlace new/narration y keyframes del Editor

- **Qué**: con 6 workers, `shell/happy-deeplink.e2e.ts` (AC-3: el «Guion» no apareció en 5 s) y `editor/happy-logo-keyframes-export.e2e.ts` fallaron una vez el 2026-12-02 (rama de la spec 051); con `--workers=1` pasan, y en el pre-push siguiente pasaron.
- **Ya resuelto**: `subtitles/happy-speakers.e2e.ts` fallaba porque esperaba el texto «Ana M.» en la pantalla, que no siempre se pinta tras cambiar el hablante del único cue de Ana. Ahora espera el `PUT` del cambio y mira el campo de la leyenda («Nombre de Ana M.»): 24 de 24 con `--repeat-each=24 --workers=6` (spec 051).
- **Por qué no se hizo**: no se reproduce solo; parece carga de la CPU.
- **Cuándo**: si vuelven a fallar en un pre-push.
- **Quién**: agente.
- **Qué la cierra**: reproducirlos con `--repeat-each=30 --workers=6` desde `tests/e2e/` y esperar el estado que el test supone (la sección cargada) en vez de un tiempo fijo.
