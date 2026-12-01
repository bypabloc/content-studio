# Spec 044, fase 1: archivos

## server/src/content_studio/

### Crear

- `server/src/content_studio/common/dpapi.py` — D-5.
- `server/src/content_studio/llm/chatgpt/__init__.py`, `oauth.py` (D-1 a D-4, D-6) y `store.py` (D-5, D-6).
  - Verify: `uv run pytest server/tests/unit/src/content_studio/llm/chatgpt server/tests/unit/src/content_studio/common -q`

## server/tests/

### Crear

- `server/tests/unit/src/content_studio/llm/chatgpt/__init__.py`, `fake_openai.py`, `test_oauth.py` y `test_store.py`; `server/tests/unit/src/content_studio/common/test_dpapi.py`.

### Solo lectura

- `docs/research/oauth-redes-sociales/poc/token_store.py`, `pkce.py`, `loopback.py` y `mock_provider.py`.
- `docs/research/suscripciones-ia/poc/siwc.py` y `siwc_login.py`.
