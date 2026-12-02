"""Sugerir etiquetas y un título para un ítem de la biblioteca (spec 056, D-3).

`prepare` arma el contexto del ítem (nombre, tipo, duración, etiquetas y transcripción) con `item_context`, que
también usa el chat (spec 057). Las etiquetas propuestas reusan la grafía de las que ya existen y no repiten las
del ítem.
"""

from __future__ import annotations

import json
import sqlite3
from collections.abc import Callable
from pathlib import Path

from content_studio.library import tags
from content_studio.llm import prompts

MAX_TRANSCRIPT = 4000
MAX_KNOWN = 100
SCHEMA = {
    'type': 'object',
    'properties': {
        'tags': {
            'type': 'array',
            'minItems': 1,
            'maxItems': 6,
            'items': {'type': 'string', 'minLength': 1, 'maxLength': 30},
        },
        'title': {'type': 'string', 'minLength': 1, 'maxLength': 80},
    },
    'required': ['tags', 'title'],
}
Ask = Callable[..., dict]


def _transcript(conn: sqlite3.Connection, path: str) -> str:
    row = conn.execute(
        'SELECT json_path FROM transcripts WHERE source_path = ? ORDER BY id DESC LIMIT 1', (path,)
    ).fetchone()
    if not row or not Path(row[0]).is_file():
        return ''
    segments = json.loads(Path(row[0]).read_text(encoding='utf-8')).get('segments') or []
    return ' '.join(str(segment.get('text', '')).strip() for segment in segments)[:MAX_TRANSCRIPT]


def item_context(conn: sqlite3.Connection, item_id: int) -> dict | None:
    """Nombre, tipo, duración, etiquetas y transcripción del ítem, o None si no existe."""
    row = conn.execute('SELECT id, path, kind, duration FROM library_items WHERE id = ?', (item_id,)).fetchone()
    if row is None:
        return None
    return {
        'id': row[0],
        'name': Path(row[1]).name,
        'path': row[1],
        'kind': row[2],
        'duration': row[3],
        'tags': tags.of_item(conn, row[0]),
        'transcript': _transcript(conn, row[1]),
    }


def prepare(conn: sqlite3.Connection, params: dict) -> tuple[dict, None]:
    """Agrega el contexto del ítem y las etiquetas en uso."""
    item_id = params.get('item_id')
    found = item_context(conn, item_id) if isinstance(item_id, int) else None
    known = [tag['name'] for tag in tags.list_tags(conn)][:MAX_KNOWN]
    return {**params, 'item': found, 'known_tags': known}, None


def validate(params: dict) -> list[dict]:
    """El ítem existe."""
    if not params.get('item'):
        return [{'code': 'item_not_found', 'params': {'item_id': params.get('item_id')}}]
    return []


def normalize(proposed: list[str], known: list[str], current: list[str]) -> list[str]:
    """Sin `#`, sin espacios de más, con la grafía conocida, sin repetidas ni las que el ítem ya tiene."""
    spelling = {name.casefold(): name for name in known}
    taken = {name.casefold() for name in current}
    found: list[str] = []
    for value in proposed:
        name = ' '.join(value.lstrip('#').split())
        name = spelling.get(name.casefold(), name)
        if name and name.casefold() not in taken:
            taken.add(name.casefold())
            found.append(name)
    return found


def run(params: dict, ask: Ask) -> dict:
    """Las etiquetas nuevas y un título, para que el usuario elija cuáles agregar."""
    item = params['item']
    message = prompts.render(
        'library_tags',
        name=item['name'],
        kind=item['kind'],
        duration=item['duration'] or '-',
        tags=', '.join(item['tags']) or '-',
        known=', '.join(params['known_tags']) or '-',
        transcript=item['transcript'] or '(sin transcripción)',
    )
    answer = ask([{'role': 'user', 'content': message}], SCHEMA)
    proposed = normalize(answer['tags'], params['known_tags'], item['tags'])
    return {'item_id': item['id'], 'tags': proposed, 'title': answer['title'].strip()}
