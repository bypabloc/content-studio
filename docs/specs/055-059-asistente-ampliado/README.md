# Lote 055–059: asistente ampliado

Pedido del usuario (2026-12-02): todo lo que se puede hacer con la suscripción de ChatGPT (y los demás proveedores del asistente): auditar, diagnosticar, chatear con acciones, crear guiones, llenar motion, etiquetar la biblioteca, ver la cuota y usar varias cuentas. El usuario delegó todas las decisiones.

| Spec | Qué | Rama | Depende de |
| :--- | :--- | :--- | :--- |
| [055](055-auditar-y-diagnosticar/README.md) | Auditar el guion y diagnosticar trabajos fallidos; grupo `general` | `feature/055-auditar-y-diagnosticar` | ninguna |
| [056](056-crear-con-ia/README.md) | Guion desde un tema, props de motion y etiquetas de la biblioteca | `feature/056-crear-con-ia` | 055 |
| [057](057-chat-del-asistente/README.md) | Chat con historial, contexto y acciones que encolan trabajos | `feature/057-chat-del-asistente` | 055, 056 |
| [058](058-cuentas-y-cuota/README.md) | Cuota visible de Claude, Codex y ChatGPT, y varias cuentas de ChatGPT | `feature/058-cuentas-y-cuota` | 055 |
| [059](059-verificacion-integral/README.md) | Verificación integral con los proveedores reales; borra el lote | `test/059-verificacion-integral` | 055–058 |

Todo pasa por el mismo camino de hoy: una tarea `llm.<tarea>` encolada, `client.ask` con JSON schema y validación en código, y el proveedor del grupo de la tarea. Nada se aplica sin que el usuario lo acepte.
