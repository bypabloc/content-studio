# Spec 042, fase 3: archivos

## server/src/content_studio/

### Modificar

- `server/src/content_studio/services/llm_task.py` — `prepare` con `registry.resolve`, `validate` del proveedor, `resource(params)` y `build_command` por proveedor (D-7, D-8).
- `server/src/content_studio/jobs/queue.py` — `resource(params)` del servicio si existe.
- `server/src/content_studio/jobs/llm_warm.py` — `prepare` no arranca `llama-server` para un proveedor de suscripción.
- `server/src/content_studio/llm/task_main.py` — `--provider`, `client.ask` y `EXIT_CODES` 34–37 (D-9).
- `server/src/content_studio/cli/llm.py` — `--provider`, `--model` libre y `providers`.
- `server/src/content_studio/messages/es.json`, `en.json`, `pt.json` — los cinco `error.*` de 02 §5.
  - Verify: `uv run pytest` y `python -m devtools test-runner --type=i18n`

## docs/

### Crear

- `docs/process/02-next/03-llm-cuota-visible.md` — mostrar la cuota de Claude y Codex (fuera de alcance).
- `docs/process/WARNING/042-proveedores-suscripcion.md` y su fila — los términos de cada CLI y cómo revertir (apagar el proveedor en Ajustes o `llm.provider.* = local`).

## server/tests/

### Modificar

- `server/tests/unit/src/content_studio/services/test_llm_task.py`, `server/tests/unit/src/content_studio/jobs/test_llm_warm.py`, `server/tests/unit/src/content_studio/llm/test_task_main.py`, `server/tests/unit/src/content_studio/cli/test_llm.py`.

### Solo lectura

- `server/src/content_studio/jobs/worker.py` — 299 líneas: no se toca; la decisión de no arrancar `llama-server` vive en `LlmWarm.prepare`.
