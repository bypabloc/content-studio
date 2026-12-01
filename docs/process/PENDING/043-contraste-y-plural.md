# 043: contraste de las insignias en oscuro y «1 sugerencias»

- **Qué**: en la captura de `app-check` del 2026-12-01 (`tmp/app-check/20261201-152515/shots/`), las insignias verdes de `UIStatusBadge` («Instalado», «Con sesión») casi no se leen en el tema oscuro, y el resumen de «Revisar con IA» dice «1 sugerencias» (plural fijo, previo a esta spec).
- **Por qué no se hizo**: el tono de la insignia es del catálogo de la identidad visual (spec 040) y lo usan otras pantallas; el plural es de la spec 021. Fuera del alcance de la 043.
- **Cuándo**: con el próximo pulido de la UI.
- **Quién**: agente.
- **Qué la cierra**: `app-check` en oscuro con contraste AA en `UIStatusBadge status="delivered"` y el texto en singular con una sugerencia.
