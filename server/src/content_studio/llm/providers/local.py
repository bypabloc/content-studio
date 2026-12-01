"""El modelo local (spec 021) como proveedor: solo su estado; sus pedidos siguen por `client.chat` (spec 042)."""

from __future__ import annotations

from pathlib import Path

from content_studio.llm import models
from content_studio.llm.providers.base import Provider


class LocalProvider(Provider):
    """llama-server con un GGUF: listo si están el runtime y el modelo elegido."""

    id = 'local'

    def __init__(self, root: Path, selected: str) -> None:
        """`root` es la carpeta de motores y `selected`, el modelo elegido en Ajustes."""
        self.root, self.selected = root, selected

    def status(self) -> dict:
        """Instalado si están `llama-server` y el GGUF elegido; los modelos son los del catálogo."""
        ready = models.server_path(self.root).is_file() and models.installed(self.selected, self.root)
        return {'installed': ready, 'logged_in': None, 'plan': None, 'models': list(models.MODELS)}
