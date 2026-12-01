# Spec 045, fase 1: commit

## Mensaje

```text
feat: página del callback de ChatGPT con el estilo de la app

- éxito o error según el canje, en claro y oscuro, con los textos del catálogo
- la tarjeta de Ajustes no muestra el plan cuando OpenAI no lo informa
```

## Gate del grupo

```bash
uv run ruff check && uv run ruff format --check
uv run pytest server/tests/unit/src/content_studio/llm server/tests/unit/src/content_studio/api -q
bun run --cwd client test -- assistant
python -m devtools test-runner --type=i18n,spelling,validators,ui-structure
```
