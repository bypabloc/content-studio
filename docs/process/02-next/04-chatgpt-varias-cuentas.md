---
prioridad: 04
estado: PEN
---

# ChatGPT con varias cuentas

- **Objetivo**: elegir entre varias cuentas de ChatGPT (Sign in with ChatGPT) en Ajustes > Asistente.
- **Alcance**: un registro cifrado por cuenta y un selector en la tarjeta «ChatGPT (con tu cuenta)»; no cambia el resto de los proveedores.
- **Qué lo habilita hoy**: `server/src/content_studio/llm/chatgpt/` (spec 044) con una sola cuenta en `secret.chatgpt.account`.
- **Dependencias**: el login real de [suscripciones-siwc-login](../PENDING/suscripciones-siwc-login.md).
- **Preguntas abiertas**: ¿la cuenta se elige por tarea o una para todas?
