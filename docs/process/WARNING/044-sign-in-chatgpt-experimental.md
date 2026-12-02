# 044: Sign in with ChatGPT queda experimental (preview de OpenAI)

- **Contexto**: la spec 044 implementa el flujo de token sharing para apps open source (registro dinámico, PKCE, callback en `127.0.0.1`, ID token, refresh rotado y Responses API con `store: false`). Todo está probado contra un servidor OAuth falso (`server/tests/unit/src/content_studio/llm/chatgpt/fake_openai.py`), y el 2026-12-01 el usuario inició sesión con su cuenta Plus: las seis tareas terminaron con `chatgpt` en 44 s. El ID token no trae el plan (solo `per_user_salt`): la tarjeta muestra la cuenta sin plan (spec 045). Sigue «Experimental» porque la vía es una preview de OpenAI.
- **Elegida**: el proveedor `chatgpt` sale con `experimental: true` y la tarjeta «ChatGPT (con tu cuenta)» con la insignia «Experimental». «Proveedor por tarea» solo lo ofrece con la sesión iniciada y el uso del plan aprobado. Decisiones de la implementación:
  - `store.refreshing` confirma la transacción aunque el refresh falle: dentro solo se escribe el par rotado o la sesión vencida, y los dos tienen que quedar.
  - El listener canjea el código antes de responder al navegador: la página «Listo» sale con la sesión ya guardada.
  - Si el puerto 1455 está ocupado, el listener usa uno libre (el `redirect_uri` va con ese puerto).
  - La página del callback usa el idioma de la app (`Accept-Language` del `POST /llm/chatgpt/login`), no el del navegador.
  - No hay selector de modelo para `chatgpt`: se usa `llm.model.chatgpt` si está guardado o el primer modelo de `GET /v1/models` con `visibility: list`.
  - Un error de red al pedir la URL de autorización da `502 chatgpt_unreachable` (código nuevo, con texto en los tres idiomas).
- **Descartadas**: esconder el proveedor hasta probar el login real (el usuario pidió implementarlo ya, como experimental); el Administrador de credenciales para el registro (rechaza más de 2560 bytes; se usa DPAPI en `secret.chatgpt.account`).
- **Cómo revertir**: quitar `'chatgpt': ChatgptProvider` de `llm/providers/registry.py` y la tarjeta de `AssistantSettings.tsx` (los commits de la spec 044).
- **Cómo comprobarla**: Ajustes > Asistente > «Continue with ChatGPT», iniciar sesión con la cuenta Plus y aprobar el uso del plan; después elegir ChatGPT en «Revisar el guion» y usar «Revisar con IA». `uv run studio llm script-review --provider chatgpt --text "Tienes 24 horas; es DEMO."` tiene que devolver la revisión.
- **Pendiente**: ninguno; los escenarios con token de la PoC (`docs/research/suscripciones-ia/poc/siwc.py`) quedan cubiertos por la corrida real de la app.
