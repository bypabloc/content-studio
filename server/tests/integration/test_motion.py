"""Proyecto Remotion con el motor instalado (spec 048, marcador `local`): tipos, catálogo al día y un cuadro fijo."""

from __future__ import annotations

import json
import subprocess

import pytest

from content_studio.motion import catalog, engine


@pytest.fixture
def installed():
    if not engine.ready():
        pytest.skip('the remotion engine is not installed: uv run studio engines install remotion --accept-license')


def _node(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [str(engine.node()), *args], cwd=catalog.PROJECT, capture_output=True, text=True, encoding='utf-8', timeout=600
    )


@pytest.mark.local
def test_ac5_catalog_in_sync(installed):
    """AC-5: catalog.json coincide con los esquemas zod."""
    result = _node('scripts/catalog.mjs', '--modules', str(engine.modules()), '--check')

    assert result.returncode == 0, result.stderr


@pytest.mark.local
def test_types_check(installed, tmp_path):
    """El proyecto compila con tsc contra los node_modules del motor."""
    modules = engine.modules().as_posix()
    config = tmp_path / 'tsconfig.json'
    config.write_text(
        json.dumps(
            {
                'extends': (catalog.PROJECT / 'tsconfig.json').as_posix(),
                'compilerOptions': {
                    'typeRoots': [f'{modules}/@types'],
                    'paths': {
                        '@remotion/google-fonts/*': [f'{modules}/@remotion/google-fonts/dist/cjs/*'],
                        '*': [f'{modules}/@types/*', f'{modules}/*'],
                    },
                },
                'include': [(catalog.PROJECT / 'src').as_posix()],
            }
        ),
        encoding='utf-8',
    )

    result = _node(str(engine.modules() / 'typescript' / 'bin' / 'tsc'), '-p', str(config))

    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.local
@pytest.mark.parametrize('fmt', list(catalog.FORMATS))
def test_ac9_still(installed, tmp_path, fmt):
    """AC-9: el cuadro 0 de cada formato sale con el tamaño del formato."""
    props = tmp_path / 'props.json'
    props.write_text(json.dumps({'format': fmt}), encoding='utf-8')
    (tmp_path / 'public').mkdir()
    still = tmp_path / f'{fmt}.png'
    entry = catalog.load()[0]['id']

    result = _node(
        'scripts/render.mjs',
        *('--entry', 'src/index.ts', '--composition', entry, '--props', str(props)),
        *('--public-dir', str(tmp_path / 'public'), '--modules', str(engine.modules())),
        *('--out', str(still), '--still', '0'),
    )

    assert result.returncode == 0, result.stderr
    header = still.read_bytes()[:24]
    width, height = int.from_bytes(header[16:20], 'big'), int.from_bytes(header[20:24], 'big')
    assert (width, height) == catalog.FORMATS[fmt]
