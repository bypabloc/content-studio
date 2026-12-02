"""`studio motion` (spec 048): list y render encolan con los parámetros del servicio."""

import json

import pytest

from content_studio.cli import motion as motion_cli
from content_studio.cli import submit
from content_studio.cli.main import main


@pytest.fixture
def sent(monkeypatch, tmp_path):
    calls = []
    monkeypatch.setattr(submit, 'run', lambda kind, params, db, root: calls.append((kind, params)) or 0)
    monkeypatch.setattr(motion_cli, 'main_checkout', lambda start: tmp_path)
    return calls


def test_list_prints_one_json_per_composition(capsys):
    assert main(['motion', 'list']) == 0

    first = json.loads(capsys.readouterr().out.splitlines()[0])
    assert first == {
        'id': 'violet-night-catalog',
        'theme': 'violet-night',
        'formats': ['9x16', '4x5', '1x1', '16x9'],
        'duration_s': 30.0,
    }


def test_render_queues_motion_render(sent, tmp_path):
    props = tmp_path / 'props.json'
    props.write_text('{"title": "Hola"}', encoding='utf-8')

    args = ['motion', 'render', '--composition', 'violet-night-catalog', '--format', '4x5', '--props', str(props)]

    assert main(args) == 0
    expected = {'composition': 'violet-night-catalog', 'format': '4x5', 'props': {'title': 'Hola'}}
    assert sent == [('motion.render', expected)]


def test_render_with_unreadable_props_exits_2(sent, tmp_path, capsys):
    assert main(['motion', 'render', '--composition', 'x', '--props', str(tmp_path / 'missing.json')]) == 2

    assert sent == []
    assert '--props' in capsys.readouterr().err
