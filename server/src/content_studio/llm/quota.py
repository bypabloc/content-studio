"""La cuota de cada suscripción del asistente (spec 058, D-1 a D-3), guardada en `llm.quota.<proveedor>`.

Cada proveedor informa distinto: Codex la da al pedirla (`account/rateLimits/read`), Claude la manda en cada respuesta
(`rate_limit_event`) y ChatGPT solo avisa al agotarse. Lo que se sabe queda como ventanas `{window, used_percent,
resets_at, status}` con la hora en que se supo; guardar nunca hace fallar una tarea.
"""

from __future__ import annotations

import sqlite3
from contextlib import closing
from datetime import UTC, datetime

from content_studio import paths
from content_studio.db import connection, settings
from content_studio.db.connection import utc_now

__all__ = ['iso', 'load', 'remember', 'save', 'utc_now', 'window', 'window_name']

MINUTES = {300: 'five_hour', 10_080: 'seven_day'}


def iso(epoch: object) -> str | None:
    """Segundos desde 1970 (o milisegundos) como ISO 8601 en UTC; None si no es un número.

    >>> iso(1796230800)
    '2026-12-02T17:00:00+00:00'
    >>> iso(None) is None
    True
    """
    if isinstance(epoch, bool) or not isinstance(epoch, (int, float)):
        return None
    seconds = epoch / 1000 if epoch > 10**11 else epoch
    return datetime.fromtimestamp(seconds, UTC).isoformat(timespec='seconds')


def window(kind: object, used_percent: object = None, resets_at: str | None = None, status: object = None) -> dict:
    """Una ventana de uso: su tipo, el porcentaje usado (si se sabe), cuándo se renueva y el estado."""
    used = (
        float(used_percent) if isinstance(used_percent, (int, float)) and not isinstance(used_percent, bool) else None
    )
    return {
        'window': str(kind or 'unknown'),
        'used_percent': used,
        'resets_at': resets_at,
        'status': str(status) if status else None,
    }


def window_name(minutes: object) -> str:
    """`five_hour` o `seven_day` según los minutos de la ventana, o `<n>m`."""
    return MINUTES.get(minutes, f'{minutes}m') if isinstance(minutes, int) else 'unknown'


def load(conn: sqlite3.Connection, provider: str) -> dict | None:
    """Lo último que se supo de la cuota del proveedor, o None."""
    found = settings.get(conn, f'llm.quota.{provider}')
    return found if isinstance(found, dict) and found.get('windows') else None


def save(conn: sqlite3.Connection, provider: str, windows: list[dict]) -> None:
    """Guarda las ventanas con la hora de ahora; sin ventanas, borra lo guardado."""
    if windows:
        settings.set_value(conn, f'llm.quota.{provider}', {'windows': windows, 'updated_at': utc_now()})
    else:
        conn.execute('DELETE FROM settings WHERE key = ?', (f'llm.quota.{provider}',))


def remember(provider: str, windows: list[dict]) -> None:
    """`save` en la base del trabajo, sin que un error de la base haga fallar la tarea."""
    try:
        with closing(connection.connect(paths.db_path())) as conn:
            save(conn, provider, windows)
    except (OSError, sqlite3.Error):
        return
