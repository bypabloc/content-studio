"""El registro de la cuenta de ChatGPT (spec 044, D-2, D-5 y D-6), cifrado con DPAPI en `secret.chatgpt.account`.

`secret.*` no sale por `/settings`. El host id (`llm.chatgpt.host_id`) no es secreto: es un `urn:uuid` estable por
instalación. `refreshing` serializa el refresh entre procesos con una transacción `BEGIN IMMEDIATE`; dentro solo se
escribe el par rotado o la sesión vencida, y ambos se confirman aunque haya un error.
"""

from __future__ import annotations

import base64
import json
import sqlite3
import uuid
from collections.abc import Iterator
from contextlib import contextmanager

from content_studio.common import dpapi
from content_studio.db import settings

KEY = 'secret.chatgpt.account'
HOST_KEY = 'llm.chatgpt.host_id'
KEEP = ('client_id', 'subject', 'email', 'plan')  # lo que sobrevive a cerrar sesión


def host_id(conn: sqlite3.Connection) -> str:
    """El `ext_agent_host_id` de esta instalación; se crea la primera vez (doc de OpenAI: elegido antes del login)."""
    stored = settings.get(conn, HOST_KEY)
    if isinstance(stored, str) and stored.startswith('urn:uuid:'):
        return stored
    created = f'urn:uuid:{uuid.uuid4()}'
    settings.set_value(conn, HOST_KEY, created)
    return created


def load(conn: sqlite3.Connection) -> dict | None:
    """El registro descifrado, o None si no hay ninguno (o no se puede descifrar: otro usuario de Windows)."""
    stored = settings.get(conn, KEY)
    if not isinstance(stored, str) or not dpapi.available():
        return None
    try:
        return json.loads(dpapi.unprotect(base64.b64decode(stored)))
    except (OSError, ValueError):
        return None


def save(conn: sqlite3.Connection, record: dict) -> None:
    """Guarda el registro cifrado."""
    blob = dpapi.protect(json.dumps(record).encode('utf-8'))
    settings.set_value(conn, KEY, base64.b64encode(blob).decode('ascii'))


def clear_tokens(conn: sqlite3.Connection, state: str = 'signed_out') -> None:
    """Borra los tokens y conserva el client_id y la identidad para una reautorización."""
    record = load(conn)
    if record is None:
        return
    save(conn, {**{key: record.get(key) for key in KEEP}, 'state': state})


@contextmanager
def refreshing(conn: sqlite3.Connection) -> Iterator[None]:
    """Una transacción de escritura exclusiva: el segundo proceso espera (busy_timeout) y lee el par ya rotado."""
    conn.execute('BEGIN IMMEDIATE')
    try:
        yield
    finally:
        conn.execute('COMMIT')  # lo escrito adentro es el par rotado o la sesión vencida: ambos deben quedar
