# Spec 042, fase 1: commit

Una fase es un grupo de commit: deja verdes ruff y pytest de su changeset.

## Mensaje

```text
feat: transporte común y runner aislado para los proveedores del asistente

- client.ask reintenta una vez con el error sobre cualquier transporte; chat delega en ask
- providers/cli.run lanza un CLI con el prompt por stdin, en una carpeta vacía y sin variables de Claude Code
```

El tipo coincide con el prefijo de la rama (`git-workflow.md`); sin atribución de IA.

## Gate del grupo

```bash
uv run ruff check && uv run ruff format --check
uv run pytest
python -m devtools test-runner --type=validators,i18n
```

Nunca por grupo: los CLIs reales, `pytest -m local`, e2e ni la validación headless (van en la verificación final).

## Al cerrar la fase

- [ ] Fila de la fase en el README con su commit y estado `IMP`; filas de la matriz de verificación marcadas.
- [ ] Fichas WARNING/PENDING que surgieron en esta fase, en este mismo commit.
