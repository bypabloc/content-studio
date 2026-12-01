# Lote 042–044: proveedores del asistente con la suscripción del usuario

Pedido del usuario (2026-12-01): implementar cada vía de [la investigación](../../research/suscripciones-ia/README.md) y poder cambiarlas por tarea. Se ejecuta en orden con `run-specs`; cada spec es una rama y un PR a `dev`. La 044 hace la verificación integral y borra esta carpeta.

| Spec | Qué | Depende de |
| :--- | :--- | :--- |
| [042-proveedores-server](042-proveedores-server/README.md) | Núcleo, `claude`, `codex` y `agy` en el server, la cola y `studio llm` | — |
| [043-proveedores-ui](043-proveedores-ui/README.md) | `GET /llm/providers`, Ajustes por tarea y botones de IA | 042 |
| [044-sign-in-chatgpt](044-sign-in-chatgpt/README.md) | Sign in with ChatGPT experimental y verificación integral | 042, 043 |

Decisiones del usuario (2026-12-01): Sign in with ChatGPT se implementa ya como experimental; Codex CLI se incluye con aviso de uso personal; el proveedor se elige por tarea.
