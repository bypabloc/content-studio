# Spec 043, fase 2: commit

## Mensaje

```text
feat: proveedor del asistente por tarea en Ajustes y en los botones de IA

- Ajustes > Asistente elige el proveedor de cada grupo de tareas y muestra el estado, el modelo y el login de cada CLI
- los botones de IA usan el proveedor de su tarea y llevan a Ajustes si falta la sesión
```

## Gate del grupo

```bash
uv run ruff check && uv run ruff format --check
uv run pytest
bun run --cwd client test
python -m devtools test-runner --type=i18n,ui-structure,typecheck
```

## Al cerrar la fase

- [ ] Fila de la fase en el README con su commit y estado `IMP`; filas de la matriz marcadas.
