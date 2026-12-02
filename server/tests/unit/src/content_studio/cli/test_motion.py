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


def test_analyze_queues_motion_analyze(sent, tmp_path):
    video = tmp_path / 'ref.mp4'

    assert main(['motion', 'analyze', str(video), '--scene-threshold', '0.2']) == 0

    assert sent == [('motion.analyze', {'input': str(video), 'scene_threshold': 0.2})]


def test_pick_out_of_frame_exits_2(monkeypatch, capsys):
    def out(video, t, points):
        raise motion_cli.pick.OutOfFrame(2000, 5, 1080, 1920)

    monkeypatch.setattr(motion_cli.pick, 'pick', out)

    assert main(['motion', 'pick', 'ref.mp4', '--at', '1', '--xy', '2000,5']) == 2
    assert '2000,5' in capsys.readouterr().err


def test_pick_prints_one_json_per_point(monkeypatch, capsys):
    monkeypatch.setattr(motion_cli.pick, 'pick', lambda video, t, points: [{'t': t, 'x': 1, 'y': 2, 'hex': '#000000'}])

    assert main(['motion', 'pick', 'ref.mp4', '--at', '2.5', '--xy', '1,2']) == 0
    assert json.loads(capsys.readouterr().out) == {'t': 2.5, 'x': 1, 'y': 2, 'hex': '#000000'}


def test_compare_without_analysis_exits_2(tmp_path, capsys):
    assert main(['motion', 'compare', str(tmp_path), str(tmp_path)]) == 2
    assert str(tmp_path) in capsys.readouterr().err


def test_render_passes_the_media_flags(sent, tmp_path):
    args = ['motion', 'render', '--composition', 'violet-night-narrated', '--narration', 'v.wav', '--words', 'w.json']

    assert main([*args, '--music', 'm.wav', '--music-volume', '0.3']) == 0

    assert sent[0][1] == {
        'composition': 'violet-night-narrated',
        'narration': 'v.wav',
        'words': 'w.json',
        'music': 'm.wav',
        'music_volume': 0.3,
    }
