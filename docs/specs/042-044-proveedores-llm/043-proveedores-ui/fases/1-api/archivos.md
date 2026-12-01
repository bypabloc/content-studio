# Spec 043, fase 1: archivos

## server/src/content_studio/api/routes/

### Modificar

- `server/src/content_studio/api/routes/llm.py` — `GET /llm/providers` (D-1).
  - Verify: `uv run pytest server/tests/unit/src/content_studio/api/routes/test_llm.py -q`

## client/

### Modificar

- `client/src/shared/api/schema.d.ts` — regenerado (CRLF).
  - Verify: `bun run --cwd client typecheck`

## tests/

### Modificar

- `server/tests/unit/src/content_studio/api/routes/test_llm.py`.
