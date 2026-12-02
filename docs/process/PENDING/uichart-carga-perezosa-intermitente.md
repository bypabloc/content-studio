# UIChart: el test de carga perezosa vence a los 5 s bajo carga

- **Qué**: `client/tests/unit/src/shared/components/organisms/UIChart/index.test.tsx` («WHEN the chart is still loading THEN the placeholder reserves the final height») falló por timeout de 5 s dos veces en `test-runner --type=all` (specs 048 y 050) con la CPU ocupada por otras corridas; solo, pasa.
- **Por qué no se hizo**: fuera del alcance del lote de motion (no toca el client); subir el timeout o esperar de otra forma pide mirar el test.
- **Cuándo**: si vuelve a fallar en un pre-commit o pre-push.
- **Quién**: agente.
- **Qué la cierra**: el test pasa 5 veces seguidas con `test-runner --type=all` corriendo en paralelo con otra batería, o un timeout propio justificado.
