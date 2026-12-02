"""Tabla `chats` (spec 057, D-4): una conversación del asistente con su contexto y sus mensajes en JSON.

Un mensaje es `{role, content, at}`; el del asistente suma `actions` (`{tool, arguments, status, job_id?}`). El título
sale del primer mensaje del usuario si la conversación se creó sin uno.
"""

from __future__ import annotations

import json
import sqlite3

from content_studio.db.connection import utc_now

TITLE_LENGTH = 60


def _decode(row: sqlite3.Row) -> dict:
    found = dict(row)
    found['context'] = json.loads(found['context']) if found['context'] else None
    found['messages'] = json.loads(found['messages'])
    return found


def create(conn: sqlite3.Connection, title: str = '', context: dict | None = None) -> int:
    """Crea la conversación y devuelve su id."""
    now = utc_now()
    cursor = conn.execute(
        'INSERT INTO chats (title, context, created_at, updated_at) VALUES (?, ?, ?, ?)',
        (title.strip(), json.dumps(context, ensure_ascii=False) if context else None, now, now),
    )
    assert cursor.lastrowid is not None  # un INSERT siempre deja el id de la fila
    return cursor.lastrowid


def get(conn: sqlite3.Connection, chat_id: int) -> dict | None:
    """La conversación con su contexto y sus mensajes, o None."""
    row = conn.execute('SELECT * FROM chats WHERE id = ?', (chat_id,)).fetchone()
    return None if row is None else _decode(row)


def list_chats(conn: sqlite3.Connection) -> list[dict]:
    """Las conversaciones, la más reciente primero, sin los mensajes."""
    rows = conn.execute('SELECT id, title, updated_at FROM chats ORDER BY updated_at DESC, id DESC')
    return [dict(row) for row in rows]


def _save(conn: sqlite3.Connection, chat: dict) -> dict:
    chat['updated_at'] = utc_now()
    conn.execute(
        'UPDATE chats SET title = ?, messages = ?, updated_at = ? WHERE id = ?',
        (chat['title'], json.dumps(chat['messages'], ensure_ascii=False), chat['updated_at'], chat['id']),
    )
    return chat


def append(conn: sqlite3.Connection, chat_id: int, message: dict) -> dict:
    """Agrega un mensaje (con su hora) y devuelve la conversación. LookupError si no existe."""
    chat = get(conn, chat_id)
    if chat is None:
        raise LookupError(f'chat {chat_id} does not exist')
    chat['messages'].append({**message, 'at': utc_now()})
    if not chat['title'] and message['role'] == 'user':
        chat['title'] = ' '.join(message['content'].split())[:TITLE_LENGTH]
    return _save(conn, chat)


def update_action(conn: sqlite3.Connection, chat_id: int, message: int, action: int, **fields: object) -> dict:
    """Cambia una acción propuesta (su estado y su trabajo). LookupError si no existe la acción."""
    chat = get(conn, chat_id)
    try:
        target = chat['messages'][message]['actions'][action] if chat else None
    except (IndexError, KeyError, TypeError):
        target = None
    if chat is None or target is None or message < 0 or action < 0:
        raise LookupError(f'action {message}.{action} of chat {chat_id} does not exist')
    target.update(fields)
    return _save(conn, chat)


def delete(conn: sqlite3.Connection, chat_id: int) -> bool:
    """Borra la conversación; False si no existía."""
    return conn.execute('DELETE FROM chats WHERE id = ?', (chat_id,)).rowcount > 0
