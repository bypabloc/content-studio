"""Caché del bundle de webpack de Remotion (spec 051, D-2): `bundle()` corre solo si cambian las fuentes o el lock.

La carpeta es `<motor>/motion/cache/bundle-<clave>/` y solo queda la última: la crea y la borra el motor.
"""

from __future__ import annotations

import hashlib
import shutil
from pathlib import Path

from content_studio.motion import engine

PREFIX = 'bundle-'


def key(src: Path, lock: Path) -> str:
    """sha256 de las rutas relativas y el contenido de cada archivo de `src`, en orden, y del lock; 16 caracteres."""
    digest = hashlib.sha256()
    for path in sorted(item for item in src.rglob('*') if item.is_file()):
        digest.update(path.relative_to(src).as_posix().encode('utf-8') + b'\0')
        digest.update(path.read_bytes() + b'\0')
    digest.update(lock.read_bytes())
    return digest.hexdigest()[:16]


def folder(value: str) -> Path:
    """La carpeta del bundle con esa clave."""
    return engine.home() / 'cache' / f'{PREFIX}{value}'


def prune(keep: Path) -> None:
    """Borra los bundles de otras claves; no toca nada que no empiece con `bundle-`."""
    for path in keep.parent.glob(f'{PREFIX}*'):
        if path != keep and path.is_dir():
            shutil.rmtree(path, ignore_errors=True)
