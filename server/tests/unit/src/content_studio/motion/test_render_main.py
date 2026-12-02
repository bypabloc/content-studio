"""render_main con un Node simulado (spec 048, AC-8)."""

import json
import sys
from pathlib import Path

from content_studio.motion import render_main

FAKE = """
import json, sys
args = sys.argv[1:]
out = args[args.index('--out') + 1]
if '--fail' in open(args[args.index('--props') + 1], encoding='utf-8').read():
    print('boom', file=sys.stderr)
    sys.exit(1)
for value, stage in ((0.0, 'bundling'), (0.5, 'rendering'), (1.0, 'encoding')):
    print(json.dumps({'progress': value, 'stage': stage}), flush=True)
print('Downloading Chrome Headless Shell', flush=True)
open(out, 'wb').close()
print(json.dumps({'done': out}), flush=True)
"""


def _fake_node(monkeypatch, tmp_path):
    script = tmp_path / 'render.py'
    script.write_text(FAKE, encoding='utf-8')
    emitted = []
    monkeypatch.setattr(render_main.engine, 'node', lambda: Path(sys.executable))
    monkeypatch.setattr(render_main.engine, 'home', lambda: tmp_path / 'engine')
    monkeypatch.setattr(render_main.engine, 'modules', lambda: tmp_path / 'node_modules')
    monkeypatch.setattr(render_main, 'SCRIPT', script)
    monkeypatch.setattr(render_main.progress, 'emit', lambda p, stage: emitted.append((p, stage)))
    monkeypatch.setattr(
        render_main, '_measure', lambda path: {'width': 1080, 'height': 1920, 'fps': 30.0, 'duration_s': 30.0}
    )
    return emitted


def test_ac8_progress_and_result(monkeypatch, tmp_path):
    """AC-8: el avance pasa a progress.emit, quedan el MP4 y result.json, y sale con 0."""
    emitted = _fake_node(monkeypatch, tmp_path)
    out = tmp_path / 'job'

    code = render_main.main(['--composition', 'violet-night-catalog', '--format', '9x16', '--out-dir', str(out)])

    assert code == 0
    assert (0.5, 'rendering') in emitted
    assert emitted[-1] == (1, 'done')
    document = json.loads((out / 'result.json').read_text(encoding='utf-8'))
    assert document['path'] == str(out / 'violet-night-catalog-9x16.mp4')
    assert {key: document[key] for key in ('width', 'height', 'fps', 'duration_s')} == {
        'width': 1080,
        'height': 1920,
        'fps': 30.0,
        'duration_s': 30.0,
    }
    assert sorted(path.name for path in (out / 'public' / 'sfx' / 'violet-night').iterdir())[0] == 'chime.wav'
    assert json.loads((out / 'props.json').read_text(encoding='utf-8'))['format'] == '9x16'


def test_ac8_node_failure(monkeypatch, tmp_path):
    """AC-8: si Node sale con error, sale con 3 y no hay result.json."""
    _fake_node(monkeypatch, tmp_path)
    out = tmp_path / 'job'

    args = ['--composition', 'violet-night-catalog', '--format', '9x16', '--props', '{"x": "--fail"}']

    code = render_main.main([*args, '--out-dir', str(out)])

    assert code == 3
    assert not (out / 'result.json').exists()
