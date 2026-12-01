---
prioridad: 03
estado: PEN
---

# Mostrar la cuota restante de cada suscripción del asistente

- **Objetivo**: que Ajustes > Asistente y la cola digan cuánto queda de la ventana de uso de Claude y de Codex antes de lanzar una tarea.
- **Alcance**: Claude informa `rate_limit_event` (`status`, `resetsAt`, `rateLimitType`) en `--output-format stream-json --verbose`; Codex, `account/rateLimits/read` en `app-server` (porcentaje usado de la ventana de 300 min y de la semanal). Antigravity no lo expone.
- **Origen**: fuera de alcance de la spec 042; medido en las PoC (`docs/research/suscripciones-ia/02-pruebas-de-concepto.md`).
