# Spec 044, fase 2: commit

Una fase es un grupo de commit: deja verdes ruff y pytest de su changeset.

## Mensaje

```text
feat: proveedor chatgpt por la Responses API con el plan del usuario

- store false, stream true, instructions y salida estructurada estricta, con reintento sin formato si la preview no la admite
```

El tipo coincide con el prefijo de la rama (`git-workflow.md`); sin atribución de IA.

## Gate del grupo

```bash
uv run ruff check && uv run ruff format --check
uv run pytest
bun run --cwd client test
python -m devtools test-runner --type=validators,i18n
```

## Al cerrar la fase

- [ ] Fila de la fase en el README con su commit y estado `IMP`; filas de la matriz marcadas.
