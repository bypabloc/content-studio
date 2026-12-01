# Spec 043, fase 1: commit

## Mensaje

```text
feat: ruta del estado de los proveedores del asistente

- GET /llm/providers devuelve instalado, sesión, plan y modelos de cada proveedor, sin el correo
```

## Gate del grupo

```bash
uv run ruff check && uv run ruff format --check
uv run pytest
bun run --cwd client typecheck
```

## Al cerrar la fase

- [ ] Fila de la fase en el README con su commit y estado `IMP`.
