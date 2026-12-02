"""El inicio de sesión con ChatGPT en curso, uno por server (spec 044, AC-6).

`start` abre el listener del callback (el puerto 1455 o uno libre si está ocupado) y devuelve la URL de autorización;
el callback canjea en el hilo del listener con su propia conexión a la base. `status` dice `pending` mientras el
intento vive (10 min) y, si no, el estado del registro.
"""

from __future__ import annotations

import sqlite3
import threading
from contextlib import closing
from pathlib import Path

from content_studio.db import connection
from content_studio.llm.chatgpt import oauth, page, store

_lock = threading.Lock()
_current: dict = {}  # attempt, listener, done (Event), error (código del último intento fallido)


class LoginPending(RuntimeError):
    """Ya hay un inicio de sesión en curso."""


def _pending() -> bool:
    attempt, done = _current.get('attempt'), _current.get('done')
    if attempt is None or done is None or done.is_set():
        return False
    if attempt.expired:
        _close()
        return False
    return True


def _close() -> None:
    listener = _current.pop('listener', None)
    _current.pop('attempt', None)
    if listener is not None:
        listener.close()


def start(db: Path, locale: str, on_change: object = None, new_account: bool = False) -> str:
    """Empieza un intento y devuelve la URL de autorización; `LoginPending` si ya hay uno vivo.

    Con `new_account` (spec 058) no reusa el registro activo: el registro dinámico emite un client_id para la
    otra cuenta.

    El navegador recibe la página de éxito o la de error (spec 045) en el idioma `locale`.
    """
    with _lock:
        if _pending():
            raise LoginPending
        _close()
        with closing(connection.connect(db)) as conn:
            account, host = (None if new_account else store.load(conn)), store.host_id(conn)
        done = threading.Event()

        def respond(query: dict) -> str:
            conn = connection.connect(db)
            try:
                oauth.complete(conn, _current['attempt'], query)
                _current['error'] = None
            except oauth.OAuthError as error:
                _current['error'] = error.code
            finally:
                conn.close()
                done.set()
                if callable(on_change):
                    on_change()
            return page.render(locale, _current['error'])

        try:
            listener = oauth.Listener(oauth.PORT, respond)
        except OSError:
            listener = oauth.Listener(0, respond)
        attempt = oauth.new_attempt(listener.port, account)
        _current.update(attempt=attempt, listener=listener, done=done, error=None)
        try:
            return oauth.authorize_url(attempt, host, account)
        except OSError:
            _close()
            raise


def cancel() -> None:
    """Deja de escuchar el callback (cerrar sesión o un intento abandonado)."""
    with _lock:
        _close()
        _current.clear()


def status(conn: sqlite3.Connection) -> dict:
    """`signed_out`, `pending`, `signed_in` (con correo y plan) o `expired`; nunca un token."""
    record = store.load(conn) or {}
    state = 'pending' if _pending() else record.get('state') or 'signed_out'
    signed_in = state == 'signed_in'
    return {
        'state': state,
        'email': record.get('email') if signed_in else None,
        'plan': record.get('plan') if signed_in else None,
        'plan_usage': bool(record.get('plan_usage')) and signed_in,
        'error': _current.get('error'),
    }
