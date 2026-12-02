# e2e intermitente: renombrar un hablante en Subtítulos

- **Qué**: `tests/e2e/subtitles/happy-speakers.e2e.ts` falló una vez en el pre-push del 2026-12-01 (rama de la spec 047): tras elegir «Hablante 2» y renombrar a «Ana M.», el texto no apareció en 5 s. Aislado pasa 6 de 6 veces (`bunx playwright test subtitles/happy-speakers.e2e.ts --repeat-each=6` desde `tests/e2e/`).
- **Por qué no se hizo**: no se reproduce solo. La hipótesis es que el guardado automático del cambio de hablante vuelve a pintar la leyenda y pisa el nombre que se está escribiendo.
- **Cuándo**: si vuelve a fallar en un pre-push.
- **Quién**: agente.
- **Qué la cierra**: reproducirlo con carga (`--repeat-each=30 --workers=6`); si es el guardado, esperar el `PUT /subtitles/7` del cambio de hablante antes de renombrar, o que la leyenda no pise un campo con foco.
