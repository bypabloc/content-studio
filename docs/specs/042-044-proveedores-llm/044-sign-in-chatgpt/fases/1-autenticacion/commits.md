# Spec 044, fase 1: commit

Una fase es un grupo de commit: deja verdes ruff y pytest de su changeset.

## Mensaje

```text
feat: inicio de sesión con ChatGPT y registro cifrado con DPAPI

- flujo de token sharing para apps open source: registro dinámico, PKCE, callback en loopback y validación del ID token
- refresh serializado entre procesos y logout con revocación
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
