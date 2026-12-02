"""Rutas del motor remotion instalado: su carpeta, el node.exe portable y los node_modules (spec 048)."""

from __future__ import annotations

from pathlib import Path

from content_studio import paths
from content_studio.engines import installer, recipes

ENGINE = 'remotion'


def _npm_step() -> dict:
    return next(step for step in recipes.load(ENGINE).steps if step['kind'] == 'npm')


def home() -> Path:
    """La carpeta `motion/` del motor dentro de la carpeta de motores."""
    return installer.engine_venv(recipes.load(ENGINE), paths.engines_dir()).parent


def node() -> Path:
    """El node.exe que bajó la receta."""
    return home() / _npm_step()['node']


def modules() -> Path:
    """Los node_modules que instaló `npm ci`; el bundler los resuelve desde ahí (D-5)."""
    return home() / _npm_step()['into'] / 'node_modules'


def ready() -> bool:
    """True si el motor terminó de instalarse y tiene Node y el renderer de Remotion."""
    recipe = recipes.load(ENGINE)
    return (
        installer.managed_ready(recipe, paths.engines_dir())
        and node().is_file()
        and (modules() / '@remotion' / 'renderer').is_dir()
    )
