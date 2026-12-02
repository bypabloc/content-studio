"""`studio engines`: listar, instalar, verificar, reparar y desinstalar motores, con la licencia aceptada (spec 048)."""

from __future__ import annotations

import argparse
import json
import sys
from contextlib import closing

from content_studio import paths
from content_studio.cli import submit
from content_studio.common.checkout import main_checkout
from content_studio.db import connection, schema, settings
from content_studio.engines import installer, recipes


def add_subcommand(sub: argparse._SubParsersAction, db_flag: argparse.ArgumentParser) -> None:
    """El subcomando `engines` con sus acciones."""
    engines = sub.add_parser('engines', help='list, install, verify, repair and uninstall engines')
    engine_cmds = engines.add_subparsers(dest='action', required=True, metavar='action')
    engine_cmds.add_parser('list', parents=[db_flag], help='engines, ownership and verification status')
    for action in ('install', 'verify', 'repair', 'uninstall'):
        command = engine_cmds.add_parser(action, parents=[db_flag], help=f'{action} an engine')
        command.add_argument('engine', help='engine identifier from the catalog')
        if action == 'uninstall':
            command.add_argument('--force', action='store_true', help='confirm removal of the known external venv')
        if action == 'install':
            command.add_argument(
                '--accept-license', action='store_true', help='accept the engine license before installing'
            )


def _accept_license(args: argparse.Namespace) -> int:
    """Una receta con accept_license exige --accept-license la primera vez; el flag guarda la aceptación (spec 048)."""
    try:
        recipe = recipes.load(args.engine)
    except (FileNotFoundError, ValueError):
        return 0  # el servicio responde unknown_engine
    if not recipe.accept_license:
        return 0
    key = f'license.accepted.{recipe.engine}'
    with closing(connection.connect(args.db)) as conn:
        schema.migrate(conn)
        if args.accept_license:
            print(f'{recipe.license}. Terms: https://www.remotion.dev/license')
            settings.set_value(conn, key, True)
        elif settings.get(conn, key) is not True:
            print('engine_license_required: pass --accept-license to accept the engine license', file=sys.stderr)
            return 2
    return 0


def run(args: argparse.Namespace) -> int:
    """Lista motores o envía la acción al servicio compartido con la API."""
    if args.action == 'list':
        with closing(connection.connect(args.db)) as conn:
            schema.migrate(conn)
            print(json.dumps(installer.list_engines(conn, paths.engines_dir(args.db)), ensure_ascii=False, indent=2))
        return 0
    if args.action == 'uninstall':
        kind = 'engine.uninstall'
    elif args.action == 'verify':
        kind = 'engine.verify'
    else:
        kind = 'engine.install'
    if args.action == 'install' and (code := _accept_license(args)):
        return code
    params = {'engine': args.engine}
    if args.action in ('install', 'repair'):
        params['repair'] = args.action == 'repair'
    elif args.action == 'uninstall':
        params['force'] = args.force
    return submit.run(kind, params, args.db, main_checkout(paths.ROOT))
