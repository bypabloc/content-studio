# suscripciones-ia: probar Sign in with ChatGPT con un login real

- **Qué**: el proveedor `chatgpt` (spec 044) y los escenarios `siwc.models_with_token`, `responses_plain`, `responses_json_schema` y `refresh_rotates` de [las pruebas de concepto](../../research/suscripciones-ia/02-pruebas-de-concepto.md) necesitan iniciar sesión con ChatGPT y aprobar el uso del plan. Falta confirmar que la preview acepta `text.format` con `json_schema` (si no, el proveedor reintenta sin formato), que el refresh rota y las seis tareas con `chatgpt`.
- **Por qué no se hizo**: el login es interactivo en el navegador y lo hace el usuario; el 2026-12-01 no se completó. Lo demás está probado contra un servidor OAuth falso.
- **Cuándo**: antes de quitarle «Experimental» al proveedor ([WARNING](../WARNING/044-sign-in-chatgpt-experimental.md)).
- **Quién**: usuario (el login) y agente (las corridas).
- **Qué la cierra**: en la app, Ajustes > Asistente > «Continue with ChatGPT», iniciar sesión y aprobar el uso del plan (la tarjeta dice «Sesión iniciada como … · plan …»). Después, `uv run studio llm script-review --provider chatgpt --text "Tienes 24 horas; es DEMO."` y `uv run studio llm music-caption --provider chatgpt "piano tranquilo"` terminan bien, y `uv run python docs/research/suscripciones-ia/poc/run_all.py siwc` (tras `siwc_login.py`) corre sin escenarios saltados.
