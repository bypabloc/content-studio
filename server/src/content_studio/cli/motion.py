"""`studio motion` (spec 048): listar composiciones y renderizarlas con Remotion."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from content_studio import paths
from content_studio.cli import submit
from content_studio.common.checkout import main_checkout
from content_studio.motion import catalog


def add_subcommand(sub: argparse._SubParsersAction, db_flag: argparse.ArgumentParser) -> None:
    """El subcomando `motion` con `render` y `list`."""
    motion = sub.add_parser('motion', help='motion graphics with Remotion: list and render compositions')
    actions = motion.add_subparsers(dest='action', required=True, metavar='action')
    render = actions.add_parser('render', parents=[db_flag], help='render a composition to out/motion/')
    render.add_argument('--composition', required=True, help='composition id from studio motion list')
    render.add_argument('--format', help='output format: 9x16, 4x5, 1x1 or 16x9 (default: the first one)')
    render.add_argument('--props', type=Path, help='JSON file with an object of composition props')
    actions.add_parser('list', help='compositions, theme, formats and duration, one JSON per line')


def run(args: argparse.Namespace) -> int:
    """`list` imprime el catálogo; `render` encola `motion.render` y lo corre aquí."""
    if args.action == 'list':
        for entry in catalog.load():
            duration = round(entry['durationInFrames'] / entry['fps'], 3)
            line = {'id': entry['id'], 'theme': entry['theme'], 'formats': entry['formats'], 'duration_s': duration}
            print(json.dumps(line, ensure_ascii=False))
        return 0
    params: dict = {'composition': args.composition}
    if args.format:
        params['format'] = args.format
    if args.props:
        try:
            params['props'] = json.loads(args.props.read_text(encoding='utf-8'))
        except (OSError, ValueError) as error:
            print(f'Cannot read --props {args.props}: {error}', file=sys.stderr)
            return 2
    return submit.run('motion.render', params, args.db, main_checkout(paths.ROOT))
