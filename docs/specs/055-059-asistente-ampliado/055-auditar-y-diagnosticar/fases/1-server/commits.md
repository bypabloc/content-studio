# Spec 055, fase 1: commit

## Mensaje

```text
feat: tareas del asistente para auditar el guion y diagnosticar trabajos

- script_audit (grupo script) y job_diagnose (grupo general nuevo), con CLI
```

## Gate del grupo

```bash
uv run ruff check && uv run ruff format --check
uv run pytest
```

## Al cerrar la fase

- [ ] Fila F1 en `IMP` con su commit.
