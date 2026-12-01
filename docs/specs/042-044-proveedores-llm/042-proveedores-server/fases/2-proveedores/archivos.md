# Spec 042, fase 2: archivos

## server/src/content_studio/llm/

### Crear

- `server/src/content_studio/llm/providers/base.py` — `Provider` y `split` (D-2).
- `server/src/content_studio/llm/providers/claude.py` — D-3, D-4.
- `server/src/content_studio/llm/providers/codex.py` — D-5, D-6, D-10.
- `server/src/content_studio/llm/providers/agy.py` — D-4.
- `server/src/content_studio/llm/providers/local.py` — el `send` de `llama-server` y su estado.
- `server/src/content_studio/llm/providers/registry.py` — `PROVIDERS`, `GROUPS`, `resolve`, `status_all`.
  - Verify: `uv run pytest server/tests/unit/src/content_studio/llm/providers -q`

### Modificar

- `server/src/content_studio/llm/schema.py` — `strict` (D-6).
  - Verify: `uv run pytest server/tests/unit/src/content_studio/llm/test_schema.py -q`

## server/tests/

### Crear

- `server/tests/unit/src/content_studio/llm/providers/test_claude.py`, `test_codex.py`, `test_agy.py`, `test_registry.py`.

### Modificar

- `server/tests/unit/src/content_studio/llm/test_schema.py` — `strict`.

### Solo lectura

- `docs/research/suscripciones-ia/poc/claude_cli.py`, `codex_cli.py`, `agy_cli.py` — banderas y formatos medidos.
