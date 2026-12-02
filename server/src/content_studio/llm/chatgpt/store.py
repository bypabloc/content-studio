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
SAVED_KEY = 'secret.chatgpt.saved'  # spec 058, D-4: las otras cuentas, también cifradas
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


def _read(conn: sqlite3.Connection, key: str) -> object:
    stored = settings.get(conn, key)
    if not isinstance(stored, str) or not dpapi.available():
        return None
    try:
        return json.loads(dpapi.unprotect(base64.b64decode(stored)))
    except (OSError, ValueError):
        return None


def _write(conn: sqlite3.Connection, key: str, value: object) -> None:
    blob = dpapi.protect(json.dumps(value).encode('utf-8'))
    settings.set_value(conn, key, base64.b64encode(blob).decode('ascii'))


def load(conn: sqlite3.Connection) -> dict | None:
    """El registro descifrado, o None si no hay ninguno (o no se puede descifrar: otro usuario de Windows)."""
    found = _read(conn, KEY)
    return found if isinstance(found, dict) else None


def save(conn: sqlite3.Connection, record: dict) -> None:
    """Guarda el registro cifrado."""
    _write(conn, KEY, record)


def saved(conn: sqlite3.Connection) -> list[dict]:
    """Las cuentas guardadas que no están activas (spec 058, D-4)."""
    found = _read(conn, SAVED_KEY)
    return [item for item in found if isinstance(item, dict)] if isinstance(found, list) else []


def keep_previous(conn: sqlite3.Connection, subject: str | None) -> None:
    """Antes de guardar la cuenta `subject` como activa: la activa de otra persona pasa a las guardadas."""
    current = load(conn)
    others = [item for item in saved(conn) if item.get('subject') not in (subject, (current or {}).get('subject'))]
    if current and current.get('subject') and current['subject'] != subject:
        others.append(current)
    _write(conn, SAVED_KEY, others)


def switch(conn: sqlite3.Connection, subject: str) -> None:
    """Activa una cuenta guardada; la activa pasa a las guardadas. LookupError si no está guardada."""
    target = next((item for item in saved(conn) if item.get('subject') == subject), None)
    if target is None:
        raise LookupError(subject)
    keep_previous(conn, subject)
    save(conn, target)


def forget(conn: sqlite3.Connection, subject: str) -> bool:
    """Borra una cuenta guardada (la activa se cierra con cerrar sesión); False si no estaba."""
    found = saved(conn)
    rest = [item for item in found if item.get('subject') != subject]
    _write(conn, SAVED_KEY, rest)
    return len(rest) < len(found)


def accounts(conn: sqlite3.Connection) -> list[dict]:
    """La activa y las guardadas, con correo, plan y estado; nunca un token."""
    current = load(conn)
    listed = [({**current, 'active': True}) if current and current.get('subject') else None]
    listed += [{**item, 'active': False} for item in saved(conn)]
    keys = ('subject', 'email', 'plan', 'state', 'active')
    return [{key: item.get(key) for key in keys} for item in listed if item]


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
