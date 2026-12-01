# Spec 043, fase 1: API

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `043-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-043/` o `tmp/spec-043/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: el client puede leer el estado de los proveedores. **AC**: AC-1. **Depende de**: la 042 en `dev`.

## Ciclos TDD

#### Ciclo C1: `GET /llm/providers` [AC-1]

- **RED**: `server/tests/unit/src/content_studio/api/routes/test_llm.py`
  - `test_ac1_providers_lists_status`: con `registry.status_all` simulado, la respuesta trae los cuatro ids y ningún campo `email`.
  - `test_ac1_refresh_passes_through`: `?refresh=true` llega como `refresh=True`.
- **GREEN**: `server/src/content_studio/api/routes/llm.py` (`LlmProvider`, `providers`); regenerar `client/src/shared/api/schema.d.ts`. Verify: `uv run pytest server/tests/unit/src/content_studio/api/routes/test_llm.py -q`.
- **REFACTOR**: ninguno.

## Matriz e2e

No aplica.
