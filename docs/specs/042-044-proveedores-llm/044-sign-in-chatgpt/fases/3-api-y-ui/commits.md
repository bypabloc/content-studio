# Spec 044, fase 3: commit

Una fase es un grupo de commit: deja verdes ruff y pytest de su changeset.

## Mensaje

```text
feat: iniciar sesión con ChatGPT desde Ajustes > Asistente

- tarjeta experimental con Continue with ChatGPT, estado de la cuenta y cierre de sesión; chatgpt se elige por tarea con la sesión iniciada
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
