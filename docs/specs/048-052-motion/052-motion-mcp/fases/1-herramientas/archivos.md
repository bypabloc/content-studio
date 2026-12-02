# Spec 052, fase 1: archivos

Rutas desde la raíz, agrupadas por módulo. Cada archivo con su verificación; cada archivo de fuente queda en 300 líneas o menos (`codigo-python.md`).

## server/src/content_studio/mcp_server/

### Modificar

- `catalog.py`, `tools.py`.
  - Verify: `uv run pytest server/tests/unit/src/content_studio/mcp_server -q`
- Tests: `test_catalog.py`, `test_tools.py`.
- `docs/process/01-done/motion.md` — herramientas MCP.

### Solo lectura

- `mcp_server/api_client.py` — cómo llama una herramienta a la API.
