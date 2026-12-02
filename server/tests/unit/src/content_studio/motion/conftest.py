"""Node simulado para render_main: copia las props, imprime avance y crea las salidas (specs 048 y 051)."""

import sys
from pathlib import Path

import pytest

from content_studio.motion import render_main

FAKE = """
import json, shutil, sys
args = sys.argv[1:]
shutil.copyfile(args[args.index('--props') + 1], args[args.index('--out') + 1] + '.props.json')
out = args[args.index('--out') + 1]
if '--bundle-out' in args:
    import os
    os.makedirs(args[args.index('--bundle-out') + 1], exist_ok=True)
if '--fail' in open(args[args.index('--props') + 1], encoding='utf-8').read():
    print('boom', file=sys.stderr)
    sys.exit(1)
for value, stage in ((0.0, 'bundling'), (0.5, 'rendering'), (1.0, 'encoding')):
    print(json.dumps({'progress': value, 'stage': stage}), flush=True)
print('Downloading Chrome Headless Shell', flush=True)
if '--still' in args:
    for frame in args[args.index('--still') + 1].split(','):
        open(out.replace('{frame}', frame), 'wb').close()
else:
    open(out, 'wb').close()
print(json.dumps({'done': out}), flush=True)
"""


@pytest.fixture
def fake_node(monkeypatch, tmp_path):
    """Lista de (avance, etapa) emitidos; Node es la Python de las pruebas corriendo FAKE."""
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
