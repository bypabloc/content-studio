# Spec 042, fase 3: commit

Una fase es un grupo de commit: deja verdes ruff y pytest de su changeset.

## Mensaje

```text
feat: proveedor del asistente por tarea en la cola y en studio llm

- cada grupo de tareas usa llm.provider.<grupo>; los de suscripción van a la cola de CPU sin el candado de la GPU
- studio llm suma --provider y el subcomando providers; errores llm_not_logged_in, llm_quota_exceeded y compañía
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
