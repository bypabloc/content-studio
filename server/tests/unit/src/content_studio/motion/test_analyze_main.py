"""analyze_main con ffmpeg simulado (spec 049, AC-5)."""

import json
from types import SimpleNamespace

from content_studio.motion import analyze_main

SHOWINFO = '[Parsed_showinfo_1 @ 0] n:   0 pts:  76800 pts_time:5       duration:    512\n'
METADATA = (
    'frame:0    pts:0       pts_time:0\nlavfi.astats.Overall.RMS_level=-60\n'
    'frame:1    pts:480     pts_time:0.01\nlavfi.astats.Overall.RMS_level=-10\n'
    'lavfi.aspectralstats.1.centroid=5000\nlavfi.aspectralstats.1.flatness=0.3\n'
    'frame:2    pts:960     pts_time:0.02\nlavfi.astats.Overall.RMS_level=-60\n'
)


def _fake(monkeypatch, audio=True):
    def run(command):
        if command[-1].endswith('.png'):
            open(command[-1], 'wb').close()
            return SimpleNamespace(stdout=b'', stderr=b'')
        if 'showinfo' in ' '.join(command):
            return SimpleNamespace(stdout=b'', stderr=SHOWINFO.encode())
        if 'format=gray' in ' '.join(command):
            return SimpleNamespace(stdout=bytes(108 * 192), stderr=b'')
        return SimpleNamespace(stdout=METADATA.encode(), stderr=b'')

    monkeypatch.setattr(analyze_main, '_run', run)
    monkeypatch.setattr(analyze_main.palette, 'sample', lambda video: [(14, 14, 16)] * 90 + [(137, 133, 203)] * 10)
    monkeypatch.setattr(analyze_main.ffmpeg, 'probe_duration', lambda video: 20.0)
    monkeypatch.setattr(analyze_main.ffmpeg, 'frame_rate', lambda video: '30/1')
    monkeypatch.setattr(analyze_main.ffmpeg, 'has_audio_stream', lambda video: audio)
    monkeypatch.setattr(analyze_main.progress, 'emit', lambda p, stage: None)


def test_ac5_analyze_outputs(monkeypatch, tmp_path):
    """AC-5: hojas, tiras, paleta, cortes, eventos y una ficha con paleta, escenas y sonido llenos."""
    _fake(monkeypatch)
    out = tmp_path / 'job'

    assert analyze_main.main(['--input', str(tmp_path / 'ref.mp4'), '--out-dir', str(out)]) == 0

    names = {path.name for path in out.iterdir()}
    assert {'contact-0.png', 'contact-1.png', 'strip-0.png', 'palette.json', 'cuts.json'} <= names
    assert {'audio-events.json', 'ficha.md', 'result.json'} <= names
    assert json.loads((out / 'cuts.json').read_text(encoding='utf-8'))['cuts'] == [{'t': 5.0, 'frame': 150}]
    assert json.loads((out / 'audio-events.json').read_text(encoding='utf-8'))['events'][0]['class'] == 'click'
    text = (out / 'ficha.md').read_text(encoding='utf-8')
    assert '`#0E0E10` | 90.0 %' in text
    assert '| 0.00–5.00 | 150 |' in text
    assert '1 eventos' in text and '| click | 1 |' in text
    assert '## Lo que no se copia' in text


def test_ac5_video_without_audio(monkeypatch, tmp_path):
    """AC-5: sin audio, la lista de eventos queda vacía y la ficha lo dice."""
    _fake(monkeypatch, audio=False)
    out = tmp_path / 'job'

    analyze_main.main(['--input', str(tmp_path / 'ref.mp4'), '--out-dir', str(out)])

    assert json.loads((out / 'audio-events.json').read_text(encoding='utf-8'))['events'] == []
    assert 'no tiene audio' in (out / 'ficha.md').read_text(encoding='utf-8')
