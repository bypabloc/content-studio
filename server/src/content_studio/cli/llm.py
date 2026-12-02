"""`studio llm` (spec 021): las tareas del asistente desde la CLI. Solo sugieren: el resultado sale por stdout."""

from __future__ import annotations

import argparse
import json
import sys
from contextlib import closing
from pathlib import Path
from typing import Any

from content_studio import paths
from content_studio.cli import submit
from content_studio.common.checkout import main_checkout
from content_studio.db import chats, connection, jobs, schema
from content_studio.llm.providers import registry
from content_studio.messages import t


def add_subcommand(sub: argparse._SubParsersAction, db_flag: argparse.ArgumentParser) -> None:
    """`llm script-review|script-audit|script-draft|music-caption|motion-props|tags|diagnose|providers`."""
    parser = sub.add_parser('llm', help='assistant (local llama.cpp or your subscription CLI): JSON suggestions')
    cmds = parser.add_subparsers(dest='llm_action', required=True, metavar='action')
    model = argparse.ArgumentParser(add_help=False)
    model.add_argument('--provider', choices=sorted(registry.PROVIDERS), help='default: the one chosen in Settings')
    model.add_argument('--model', help='model of the provider; default: the chosen one (local) or the CLI default')
    review = cmds.add_parser('script-review', parents=[db_flag, model], help='review a narration script (runs here)')
    source = review.add_mutually_exclusive_group(required=True)
    source.add_argument('--text', help='script text')
    source.add_argument('--file', type=Path, help='UTF-8 text file with the script')
    review.add_argument('--all', action='store_true', help='review every paragraph, not only those with warnings')
    audit = cmds.add_parser('script-audit', parents=[db_flag, model], help='audit a narration script (runs here)')
    audit_source = audit.add_mutually_exclusive_group(required=True)
    audit_source.add_argument('--text', help='script text')
    audit_source.add_argument('--file', type=Path, help='UTF-8 text file with the script')
    audit.add_argument('--style', help='narration style for the estimated duration (default: expert)')
    diagnose = cmds.add_parser('diagnose', parents=[db_flag, model], help='explain why a job failed (runs here)')
    diagnose.add_argument('job_id', type=int, help='id of a job with status error')
    draft = cmds.add_parser('script-draft', parents=[db_flag, model], help='write a script from a topic (runs here)')
    draft.add_argument('--topic', required=True, help='what the video is about')
    draft.add_argument('--duration', type=int, default=60, help='seconds, from 15 to 600 (default: 60)')
    draft.add_argument('--notes', help='extra instructions: audience, tone, what to include')
    draft.add_argument('--style', help='narration style for the length (default: expert)')
    motion = cmds.add_parser('motion-props', parents=[db_flag, model], help='fill the texts of a motion composition')
    motion.add_argument('--composition', required=True, help='composition id (studio motion list)')
    motion.add_argument('--text', required=True, help='what the video is about')
    tag = cmds.add_parser('tags', parents=[db_flag, model], help='suggest tags and a title for a library item')
    tag.add_argument('item_id', type=int, help='id of the library item')
    chat = cmds.add_parser('chat', parents=[db_flag, model], help='ask the assistant in a conversation (runs here)')
    chat.add_argument('--text', required=True, help='your message')
    chat.add_argument('--chat', type=int, help='id of an existing conversation (default: a new one)')
    caption = cmds.add_parser(
        'music-caption', parents=[db_flag, model], help='Spanish description to an ACE-Step caption (runs here)'
    )
    caption.add_argument('description', help='what the music should sound like, in Spanish')
    status = cmds.add_parser('providers', parents=[db_flag], help='installed, signed in, plan and models of each one')
    status.add_argument('--refresh', action='store_true', help='ask the CLIs again instead of the 60 s cache')


def params(args: argparse.Namespace) -> tuple[str, dict[str, Any]]:
    """El tipo de trabajo y sus parámetros a partir de los flags."""
    found: dict[str, Any]
    if args.llm_action in ('script-review', 'script-audit'):
        text = args.text if args.text is not None else args.file.read_text(encoding='utf-8')
        if args.llm_action == 'script-review':
            found, kind = {'text': text, 'all': args.all}, 'llm.script_review'
        else:
            found, kind = {'text': text, **({'style': args.style} if args.style else {})}, 'llm.script_audit'
    elif args.llm_action == 'diagnose':
        found, kind = {'job_id': args.job_id}, 'llm.job_diagnose'
    elif args.llm_action == 'script-draft':
        found = {'topic': args.topic, 'duration': args.duration}
        found.update({key: getattr(args, key) for key in ('notes', 'style') if getattr(args, key)})
        kind = 'llm.script_draft'
    elif args.llm_action == 'motion-props':
        found, kind = {'composition': args.composition, 'text': args.text}, 'llm.motion_props'
    elif args.llm_action == 'tags':
        found, kind = {'item_id': args.item_id}, 'llm.library_tags'
    else:
        found, kind = {'description': args.description}, 'llm.music_caption'
    for name in ('provider', 'model'):
        if getattr(args, name, None):
            found[name] = getattr(args, name)
    return kind, found


def chat_turn(args: argparse.Namespace) -> int:
    """Un turno del chat: guarda el mensaje (en una conversación nueva si no viene `--chat`) y corre la respuesta."""
    with closing(connection.connect(args.db)) as conn:
        schema.migrate(conn)
        chat_id = args.chat or chats.create(conn)
        try:
            chats.append(conn, chat_id, {'role': 'user', 'content': args.text})
        except LookupError:
            print(t('error.chat_not_found', chat_id=chat_id), file=sys.stderr)
            return 2
    values = {
        'chat_id': chat_id,
        **{name: getattr(args, name) for name in ('provider', 'model') if getattr(args, name)},
    }
    result = submit.execute('llm.chat', values, args.db, main_checkout(paths.ROOT))
    if result is None:
        return 2
    if result['status'] != 'done':
        print(json.dumps({**result, 'chat_id': chat_id}, ensure_ascii=False))
        return 1
    answer = json.loads((Path(result['output_dir']) / 'result.json').read_text(encoding='utf-8'))
    print(json.dumps({'chat_id': chat_id, **answer}, ensure_ascii=False, indent=2))
    return 0


def providers(args: argparse.Namespace) -> int:
    """El estado de cada proveedor en JSON, en una línea."""
    with closing(connection.connect(args.db)) as conn:
        schema.migrate(conn)
        found = registry.status_all(conn, paths.engines_dir(args.db), refresh=args.refresh)
    print(json.dumps(found, ensure_ascii=False))
    return 0


def run(args: argparse.Namespace) -> int:
    """0 con el resultado JSON; 1 si el trabajo falló (el código y su texto a stderr); 2 si el pedido no es válido."""
    if args.llm_action == 'providers':
        return providers(args)
    if args.llm_action == 'chat':
        return chat_turn(args)
    kind, values = params(args)
    result = submit.execute(kind, values, args.db, main_checkout(paths.ROOT))
    if result is None:
        return 2
    if result['status'] != 'done':
        with closing(connection.connect(args.db)) as conn:
            code = (jobs.get(conn, result['job']) or {}).get('error_code') or 'process_failed'
        print(json.dumps({**result, 'error_code': code}, ensure_ascii=False))
        print(t(f'error.{code}'), file=sys.stderr)
        return 1
    print((Path(result['output_dir']) / 'result.json').read_text(encoding='utf-8'))
    return 0
