"""`studio motion` (spec 048): listar composiciones y renderizarlas con Remotion."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from content_studio import paths
from content_studio.cli import submit
from content_studio.common.checkout import main_checkout
from content_studio.messages import t
from content_studio.motion import catalog, compare, pick


def add_subcommand(sub: argparse._SubParsersAction, db_flag: argparse.ArgumentParser) -> None:
    """El subcomando `motion` con `render` y `list`."""
    motion = sub.add_parser('motion', help='motion graphics with Remotion: list and render compositions')
    actions = motion.add_subparsers(dest='action', required=True, metavar='action')
    render = actions.add_parser('render', parents=[db_flag], help='render a composition to out/motion/')
    render.add_argument('--composition', required=True, help='composition id from studio motion list')
    render.add_argument('--format', help='output format: 9x16, 4x5, 1x1 or 16x9 (default: the first one)')
    render.add_argument('--props', type=Path, help='JSON file with an object of composition props')
    render.add_argument('--narration', type=Path, help='narration audio (studio narration tts)')
    render.add_argument('--words', type=Path, help='word timings JSON of the narration (transcribe job)')
    render.add_argument('--music', type=Path, help='instrumental music (studio music)')
    render.add_argument('--music-volume', type=float, help='music volume from 0 to 1 (default 0.18)')
    actions.add_parser('list', help='compositions, theme, formats and duration, one JSON per line')
    analyze = actions.add_parser('analyze', parents=[db_flag], help='measure a reference video into out/motion/')
    analyze.add_argument('input', type=Path, help='reference video (it is only read)')
    analyze.add_argument('--scene-threshold', type=float, default=0.3, help='ffmpeg scene change threshold (0-1)')
    picker = actions.add_parser('pick', help='exact colors of points in one frame, one JSON per line')
    picker.add_argument('input', type=Path, help='video to read')
    picker.add_argument('--at', type=float, required=True, help='second of the frame')
    picker.add_argument('--xy', action='append', required=True, type=_point, help='point as X,Y in video pixels')
    comparer = actions.add_parser('compare', help='compare two analyze folders: colors (delta E) and scene length')
    comparer.add_argument('reference', type=Path, help='analyze folder of the reference')
    comparer.add_argument('own', type=Path, help='analyze folder of the replica')


def _point(text: str) -> tuple[int, int]:
    try:
        x, y = (int(part) for part in text.split(','))
    except ValueError:
        raise argparse.ArgumentTypeError(f'expected X,Y, got {text!r}') from None
    return x, y


def run(args: argparse.Namespace) -> int:
    """`list` imprime el catálogo; `render` encola `motion.render` y lo corre aquí."""
    if args.action == 'list':
        for entry in catalog.load():
            duration = round(entry['durationInFrames'] / entry['fps'], 3)
            line = {'id': entry['id'], 'theme': entry['theme'], 'formats': entry['formats'], 'duration_s': duration}
            print(json.dumps(line, ensure_ascii=False))
        return 0
    if args.action == 'analyze':
        analysis = {'input': str(args.input), 'scene_threshold': args.scene_threshold}
        return submit.run('motion.analyze', analysis, args.db, main_checkout(paths.ROOT))
    if args.action == 'pick':
        try:
            found = pick.pick(args.input, args.at, args.xy)
        except pick.OutOfFrame as error:
            x, y, width, height = (error.params[key] for key in ('x', 'y', 'width', 'height'))
            print(t('error.pick_out_of_frame', x=x, y=y, width=width, height=height), file=sys.stderr)
            return 2
        for line in found:
            print(json.dumps(line))
        return 0
    if args.action == 'compare':
        try:
            print(json.dumps(compare.compare(args.reference, args.own), ensure_ascii=False, indent=2))
        except compare.AnalysisNotFound as error:
            print(t('error.analysis_not_found', path=str(error)), file=sys.stderr)
            return 2
        return 0
    params: dict = {'composition': args.composition}
    if args.format:
        params['format'] = args.format
    for key in ('narration', 'words', 'music'):
        if getattr(args, key):
            params[key] = str(getattr(args, key))
    if args.music_volume is not None:
        params['music_volume'] = args.music_volume
    if args.props:
        try:
            params['props'] = json.loads(args.props.read_text(encoding='utf-8'))
        except (OSError, ValueError) as error:
            print(f'Cannot read --props {args.props}: {error}', file=sys.stderr)
            return 2
    return submit.run('motion.render', params, args.db, main_checkout(paths.ROOT))
