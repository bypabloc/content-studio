# suscripciones-ia: probar Sign in with ChatGPT con un login real

- **Qué**: los escenarios `siwc.models_with_token`, `responses_plain`, `responses_json_schema` y `refresh_rotates` de [las pruebas de concepto](../../research/suscripciones-ia/02-pruebas-de-concepto.md) necesitan iniciar sesión con ChatGPT y aprobar el uso del plan. Falta confirmar que la Responses API acepta `text.format` con `json_schema` en la preview y que el refresh rota.
- **Por qué no se hizo**: el login es interactivo en el navegador; el 2026-12-01 la ventana de 10 minutos venció sin callback.
- **Cuándo**: antes de implementar el proveedor de Sign in with ChatGPT.
- **Quién**: usuario (el login) y agente (leer el reporte).
- **Qué la cierra**: `uv run python docs/research/suscripciones-ia/poc/siwc_login.py`, iniciar sesión y aprobar; después `uv run python docs/research/suscripciones-ia/poc/run_all.py siwc` sin escenarios saltados.
