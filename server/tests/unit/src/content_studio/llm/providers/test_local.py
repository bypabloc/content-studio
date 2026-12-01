"""El modelo local como proveedor, spec 042 AC-6: listo con el runtime y el GGUF elegido."""

from content_studio.llm import models
from content_studio.llm.providers.local import LocalProvider


def test_ac6_local_status(tmp_path):
    """El local está instalado solo con el runtime y el GGUF elegido en disco."""
    local = LocalProvider(tmp_path, 'qwen3.5-9b')
    assert local.describe()['installed'] is False
    for path in (models.server_path(tmp_path), models.gguf_path('qwen3.5-9b', tmp_path)):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b'x')
    status = local.describe()
    assert status['installed'] is True and status['models'] == list(models.MODELS)
