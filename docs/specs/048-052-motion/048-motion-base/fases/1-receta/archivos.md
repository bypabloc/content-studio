# Spec 048, fase 1: archivos

Rutas desde la raíz, agrupadas por módulo. Cada archivo con su verificación; cada archivo de fuente queda en 300 líneas o menos (`codigo-python.md`).

## server/src/content_studio/engines/

### Crear

- `server/src/content_studio/engines/recipes/remotion.json` — la receta de 02 §3, con la versión de Node y su sha256 reales.
  - Verify: `uv run pytest server/tests/unit/src/content_studio/engines/test_recipes.py -q`

### Modificar

- `server/src/content_studio/engines/recipes.py` — familia `motion`, paso `npm`, campo `accept_license`.
  - Verify: `uv run pytest server/tests/unit/src/content_studio/engines/test_recipes.py -q`
- `server/src/content_studio/engines/steps.py` — `_npm`.
  - Verify: `uv run pytest server/tests/unit/src/content_studio/engines/test_steps.py -q`
- `server/src/content_studio/engines/installer.py` — `check_license` y `list_engines`.
  - Verify: `uv run pytest server/tests/unit/src/content_studio/engines/test_installer.py -q`
- `server/src/content_studio/cli/main.py` — `--accept-license` en `engines install`.
  - Verify: `uv run studio engines install --help | cat`
- `server/src/content_studio/api/routes/engines.py` — `accept_license` en el modelo de respuesta.
  - Verify: `uv run pytest server/tests/unit/src/content_studio/api -q`
- `client/src/shared/api/schema.d.ts` — regenerado con `bun run --cwd client gen:api`, nunca a mano.
  - Verify: `bun run --cwd client typecheck`
- Tests: `test_recipes.py`, `test_steps.py`, `test_installer.py` y el de CLI de motores.

### Solo lectura

- `server/src/content_studio/engines/recipes/llama-cpp.json` — patrón de un paso `download` con `verify.run`.
- `server/tests/integration/test_venvs.py` — `LIBRARIES`: `remotion` verifica `json` (su `verify.run` comprueba Node).
