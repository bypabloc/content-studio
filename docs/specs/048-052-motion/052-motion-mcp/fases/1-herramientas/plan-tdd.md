# Spec 052, fase 1: herramientas MCP

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `052-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-052/` o `tmp/spec-052/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: las dos herramientas de motion en el catálogo MCP. **AC**: AC-1, AC-2. **Depende de**: nada.

## Ciclos TDD

Ordenados por dependencia. La numeración de ciclos es global a la spec; todo AC queda cubierto por al menos un ciclo.

#### Ciclo C1: catálogo [AC-1]

- **RED**: `server/tests/unit/src/content_studio/mcp_server/test_catalog.py`: `EXPECTED` suma las dos herramientas y el conjunto `read_only` suma `studio_motion_compositions`
  - WHEN se lee `TOOLS` THEN cumple AC-1 [AC-1].
  - Falla por el motivo esperado, no por setup.
- **GREEN**: `mcp_server/catalog.py` (dos `ToolDef` y el esquema `COMPOSITIONS`). Verify: `uv run pytest server/tests/unit/src/content_studio/mcp_server -q`.
- **REFACTOR**: ninguno.

#### Ciclo C2: armado de params [AC-2]

- **RED**: `server/tests/unit/src/content_studio/mcp_server/test_tools.py::test_ac2_render_motion_params` y `test_ac2_motion_compositions`
  - WHEN entradas completas y mínimas THEN los `params` de AC-2; un error de `validate` THEN error de herramienta con su código [AC-2].
  - Falla por el motivo esperado, no por setup.
- **GREEN**: `mcp_server/tools.py` (la lista usa `GET /motion/compositions` de 051 por `api_client.py`). Verify: `uv run pytest server/tests/unit/src/content_studio/mcp_server -q`.
- **REFACTOR**: ninguno.

## Matriz e2e

No aplica.
