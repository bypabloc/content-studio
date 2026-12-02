"""El inicio de sesión en curso, uno por server (spec 044, AC-6)."""

from __future__ import annotations

import sys
import urllib.request
from pathlib import Path

import pytest

from content_studio.llm.chatgpt import login, oauth
from content_studio.messages import t

pytestmark = pytest.mark.skipif(sys.platform != 'win32', reason='DPAPI solo existe en Windows')


@pytest.fixture
def attempt(conn, fake, tmp_path, monkeypatch):
    """Un intento empezado contra el servidor falso, en un puerto libre; se cancela al terminar."""
    monkeypatch.setattr(oauth, 'PORT', 0)
    login.cancel()
    url = login.start(tmp_path / 'base.db', 'es')
    yield url
    login.cancel()


def test_ac2_the_browser_sees_the_page_of_the_outcome(conn, fake, attempt):
    """Spec 045: éxito con la página de «Sesión iniciada»; un rechazo, la de error con su código."""
    with urllib.request.urlopen(attempt, timeout=30) as answer:
        assert t('llm.chatgpt.callback.ok_title', 'es') in answer.read().decode()
    login.cancel()
    fake.options = {'deny': True}
    with urllib.request.urlopen(login.start(conn_path(conn), 'en'), timeout=30) as answer:
        html = answer.read().decode()
    assert t('llm.chatgpt.callback.failed_title', 'en') in html and 'access_denied' in html


def conn_path(conn) -> Path:
    return Path(conn.execute('PRAGMA database_list').fetchone()[2])


def test_ac6_pending_while_the_attempt_lives(conn, attempt):
    assert attempt.startswith(oauth.endpoints()['authorization_endpoint'])

    assert login.status(conn)['state'] == 'pending'


def test_ac6_a_second_start_is_refused(attempt, tmp_path):
    with pytest.raises(login.LoginPending):
        login.start(tmp_path / 'base.db', 'es')


def test_ac6_cancel_and_an_expired_attempt_stop_pending(conn, attempt, monkeypatch):
    monkeypatch.setattr(login._current['attempt'], 'started', 0.0)  # pasaron los 10 minutos

    assert login.status(conn)['state'] == 'signed_out'

    login.cancel()
    signed_out = {'state': 'signed_out', 'email': None, 'plan': None, 'plan_usage': False, 'error': None}
    assert login.status(conn) == signed_out
