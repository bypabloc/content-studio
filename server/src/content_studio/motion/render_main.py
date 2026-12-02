"""Render de una composición (spec 048, D-6): prepara los SFX, corre render.mjs con el Node del motor y
traduce su avance.

Uso: python -m content_studio.motion.render_main --composition ID --format 9x16 --props '{}' --out-dir DIR
Sale con 0 y deja `<composición>-<formato>.mp4` y `result.json`; con 3 si Node falla.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

from content_studio.common import ffmpeg, progress
from content_studio.motion import catalog, engine, sfx

SCRIPT = catalog.PROJECT / 'scripts' / 'render.mjs'
ENTRY = catalog.PROJECT / 'src' / 'index.ts'
THEME_SFX = 'violet-night'
FAILED = 3


def _public(out_dir: Path) -> Path:
    """Copia los SFX del tema (sintetizados una vez en la carpeta del motor) al `public/` del trabajo."""
    public = out_dir / 'public'
    target = public / 'sfx' / THEME_SFX
    target.mkdir(parents=True, exist_ok=True)
    for path in sfx.ensure(engine.home() / 'sfx' / THEME_SFX):
        shutil.copyfile(path, target / path.name)
    return public


def _measure(path: Path) -> dict:
    width, height = ffmpeg.video_size(path)
    return {
        'width': width,
        'height': height,
        'fps': float(Fraction(ffmpeg.frame_rate(path))),
        'duration_s': round(ffmpeg.probe_duration(path), 3),
    }


def _relay(line: str) -> None:
    """Una línea de avance de render.mjs pasa a progress.emit; el resto va al log tal cual."""
    try:
        data = json.loads(line)
    except ValueError:
        data = None
    if isinstance(data, dict) and 'progress' in data:
        progress.emit(min(float(data['progress']), 0.99), str(data.get('stage', 'rendering')))
    elif line.strip():
        print(line.rstrip(), file=sys.stderr)


def render(composition: str, fmt: str, props: dict, out_dir: Path) -> int:
    """Corre el render y escribe `result.json`; 0 si salió bien, 3 si Node falló."""
    out_dir.mkdir(parents=True, exist_ok=True)
    progress.emit(0, 'preparing')
    public = _public(out_dir)
    props_file = out_dir / 'props.json'
    props_file.write_text(json.dumps({**props, 'format': fmt}, ensure_ascii=False), encoding='utf-8')
    output = out_dir / f'{composition}-{fmt}.mp4'
    command = [
        str(engine.node()),
        str(SCRIPT),
        *('--entry', str(ENTRY), '--composition', composition, '--props', str(props_file)),
        *('--public-dir', str(public), '--modules', str(engine.modules()), '--out', str(output)),
    ]
    with subprocess.Popen(
        command, cwd=catalog.PROJECT, stdout=subprocess.PIPE, stdin=subprocess.DEVNULL, text=True, encoding='utf-8'
    ) as proc:
        for line in proc.stdout or []:
            _relay(line)
    if proc.returncode != 0 or not output.is_file():
        print(f'Remotion render failed with exit {proc.returncode}. See the lines above.', file=sys.stderr)
        return FAILED
    document = {'path': str(output), **_measure(output)}
    (out_dir / 'result.json').write_text(json.dumps(document, ensure_ascii=False, indent=2), encoding='utf-8')
    progress.emit(1, 'done')
    return 0


def main(argv: list[str] | None = None) -> int:
    """Lee los argumentos del servicio y corre el render."""
    ap = argparse.ArgumentParser(prog='motion-render', description='render a Remotion composition')
    ap.add_argument('--composition', required=True)
    ap.add_argument('--format', required=True, choices=sorted(catalog.FORMATS))
    ap.add_argument('--props', default='{}', help='JSON object with the composition props')
    ap.add_argument('--out-dir', required=True, type=Path)
    args = ap.parse_args(argv)
    return render(args.composition, args.format, json.loads(args.props), args.out_dir)


if __name__ == '__main__':
    sys.exit(main())
