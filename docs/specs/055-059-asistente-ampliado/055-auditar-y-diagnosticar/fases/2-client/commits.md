# Spec 055, fase 2: commit

## Mensaje

```text
feat: auditar el guion y diagnosticar trabajos desde la app

- Auditar con IA en Narración, Diagnosticar en la cola y el grupo general en Ajustes
```

## Gate del grupo

```bash
uv run ruff check && uv run ruff format --check
uv run pytest
bun run --cwd client typecheck && bun run --cwd client lint && bun run --cwd client test
```
