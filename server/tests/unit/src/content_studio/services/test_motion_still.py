"""Servicio motion.still (spec 051, AC-2)."""

import json
import sys

import pytest

from content_studio.services import motion_still

NARRATED = {
    'id': 'narrated',
    'fps': 30,
    'durationInFrames': 300,
    'formats': ['9x16'],
    'requires': ['narration', 'words'],
}
WORDS = {'segments': [{'words': [{'word': ' Hola', 'start': 0.1, 'end': 0.4}]}]}


@pytest.fixture
def media(monkeypatch, tmp_path):
    monkeypatch.setattr(motion_still.motion_render.engine, 'ready', lambda: True)
    monkeypatch.setattr(motion_still.catalog, 'find', lambda name: NARRATED if name == 'narrated' else None)
    monkeypatch.setattr(motion_still.ffmpeg, 'probe_duration', lambda path: 25.0)  # 25 s + 1,5 s = 795 cuadros
    voice = tmp_path / 'voz.wav'
    voice.write_bytes(b'')
    words = tmp_path / 'words.json'
    words.write_text(json.dumps(WORDS), encoding='utf-8')
    return {'composition': 'narrated', 'format': '9x16', 'narration': str(voice), 'words': str(words)}


def _codes(params):
    return [error['code'] for error in motion_still.validate(params)]


def test_ac2_still_job(media, tmp_path):
    """AC-2: las reglas de motion.render más los cuadros dentro de la duración; el comando lleva --still."""
    assert _codes({**media, 'frames': [0, 150, 600]}) == []
    assert motion_still.validate({**media, 'frames': [0, 795]}) == [
        {'code': 'invalid_still_frames', 'params': {'last': 794}}
    ]
    for frames in ([], [1] * 7, [-1], ['3'], [True], 5, None):
        assert _codes({**media, 'frames': frames}) == ['invalid_still_frames']
    assert _codes({**media, 'composition': 'nope', 'frames': [0]}) == ['unknown_composition']
    assert _codes({**media, 'words': None, 'frames': [0]}) == ['missing_motion_audio']

    command = motion_still.build_command({**media, 'frames': [0, 150, 600]}, tmp_path)

    assert command[:3] == [sys.executable, '-m', 'content_studio.motion.render_main']
    assert command[command.index('--still') + 1] == '0,150,600'
    assert command[command.index('--narration') + 1] == media['narration']
    assert motion_still.RESOURCE == 'cpu'


def test_ac2_frames_without_narration_use_the_catalog(monkeypatch):
    """AC-2: sin narración, el último cuadro es el de durationInFrames del catálogo."""
    monkeypatch.setattr(motion_still.motion_render.engine, 'ready', lambda: True)
    params = {'composition': 'violet-night-catalog', 'frames': [899]}

    assert motion_still.validate(params) == []
    assert motion_still.validate({**params, 'frames': [900]})[0]['params'] == {'last': 899}


def test_ac2_result_lists_the_images(tmp_path):
    """AC-2: result devuelve el result.json con las rutas de los PNG."""
    assert motion_still.result(tmp_path) is None
    document = {'stills': [{'frame': 0, 'path': str(tmp_path / 'a-9x16-0.png')}]}
    (tmp_path / 'result.json').write_text(json.dumps(document), encoding='utf-8')
    assert json.loads(motion_still.result(tmp_path)) == document
