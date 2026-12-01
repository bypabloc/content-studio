# Spec 042, fase 1: archivos

## server/src/content_studio/llm/

### Crear

- `server/src/content_studio/llm/providers/__init__.py` — paquete vacío.
- `server/src/content_studio/llm/providers/cli.py` — `run`, `clean_env`, `which` (D-4).
  - Verify: `uv run pytest server/tests/unit/src/content_studio/llm/providers/test_cli.py -q`

### Modificar

- `server/src/content_studio/llm/client.py` — `ask` común; `chat` delega (D-1).
  - Verify: `uv run pytest server/tests/unit/src/content_studio/llm -q`

## server/tests/

### Crear

- `server/tests/unit/src/content_studio/llm/providers/__init__.py`, `fake_cli.py` (ejecutable falso que registra lo que recibe y responde lo que le pide el test por variable de entorno) y `test_cli.py`.

### Modificar

- `server/tests/unit/src/content_studio/llm/test_client.py` — los tests de `ask`.

### Solo lectura

- `docs/research/suscripciones-ia/poc/common.py` — `clean_env` y `run` de la PoC.
