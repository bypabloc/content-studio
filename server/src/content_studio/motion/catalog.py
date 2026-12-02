"""Catálogo de composiciones de Remotion, leído de server/motion/catalog.json sin arrancar Node (D-9)."""

from __future__ import annotations

import json
from pathlib import Path

from content_studio import paths

PROJECT = paths.ROOT / 'server' / 'motion'
FILE = PROJECT / 'catalog.json'
FORMATS = {'16x9': (1920, 1080), '9x16': (1080, 1920), '4x5': (1080, 1350), '1x1': (1080, 1080)}


def load(path: Path = FILE) -> list[dict]:
    """Las composiciones publicadas, en el orden del catálogo."""
    return json.loads(path.read_text(encoding='utf-8'))


def find(composition: str, path: Path = FILE) -> dict | None:
    """La composición con ese id, o None."""
    return next((entry for entry in load(path) if entry['id'] == composition), None)
