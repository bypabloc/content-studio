"""Servicio motion.render (spec 048, AC-7)."""

import json
import sys

import pytest

from content_studio.services import motion_render


@pytest.fixture
def ready(monkeypatch):
    monkeypatch.setattr(motion_render.engine, 'ready', lambda: True)


@pytest.mark.parametrize(
    ('params', 'code'),
    [
        ({'composition': 'nope'}, 'unknown_composition'),
        ({'composition': 7}, 'unknown_composition'),
        ({'composition': 'violet-night-catalog', 'format': '21x9'}, 'unknown_motion_format'),
        ({'composition': 'violet-night-catalog', 'props': [1, 2]}, 'invalid_motion_props'),
    ],
)
def test_ac7_validate_rejects(ready, params, code):
    """AC-7: cada caso inválido devuelve su código."""
    assert [error['code'] for error in motion_render.validate(params)] == [code]


def test_ac7_engine_missing(monkeypatch):
    monkeypatch.setattr(motion_render.engine, 'ready', lambda: False)

    errors = motion_render.validate({'composition': 'violet-night-catalog'})

    assert [error['code'] for error in errors] == ['motion_engine_missing']


def test_ac7_validate_and_command(ready, tmp_path):
    """AC-7: con parámetros válidos, build_command arma render_main con la composición, el formato y las props."""
    params = {'composition': 'violet-night-catalog', 'format': '4x5', 'props': {'title': 'Hola'}}

    assert motion_render.validate(params) == []
    command = motion_render.build_command(params, tmp_path)

    assert command[:3] == [sys.executable, '-m', 'content_studio.motion.render_main']
    assert command[command.index('--composition') + 1] == 'violet-night-catalog'
    assert command[command.index('--format') + 1] == '4x5'
    assert json.loads(command[command.index('--props') + 1]) == {'title': 'Hola'}
    assert command[command.index('--out-dir') + 1] == str(tmp_path)
    assert motion_render.RESOURCE == 'cpu'


def test_default_format_is_the_first_of_the_catalog(ready, tmp_path):
    command = motion_render.build_command({'composition': 'violet-night-catalog'}, tmp_path)

    assert command[command.index('--format') + 1] == '9x16'


def test_result_reads_the_render_document(tmp_path):
    assert motion_render.result(tmp_path) is None
    (tmp_path / 'result.json').write_text('{"path": "a.mp4"}', encoding='utf-8')
    assert json.loads(motion_render.result(tmp_path)) == {'path': 'a.mp4'}
