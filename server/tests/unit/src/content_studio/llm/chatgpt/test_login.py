"""El inicio de sesión en curso, uno por server (spec 044, AC-6)."""

from __future__ import annotations

import sys

import pytest

from content_studio.llm.chatgpt import login, oauth

pytestmark = pytest.mark.skipif(sys.platform != 'win32', reason='DPAPI solo existe en Windows')


@pytest.fixture
def attempt(conn, fake, tmp_path, monkeypatch):
    """Un intento empezado contra el servidor falso, en un puerto libre; se cancela al terminar."""
    monkeypatch.setattr(oauth, 'PORT', 0)
    login.cancel()
    url = login.start(tmp_path / 'base.db', '<p>ok</p>')
    yield url
    login.cancel()


def test_ac6_pending_while_the_attempt_lives(conn, attempt):
    assert attempt.startswith(oauth.endpoints()['authorization_endpoint'])

    assert login.status(conn)['state'] == 'pending'


def test_ac6_a_second_start_is_refused(attempt, tmp_path):
    with pytest.raises(login.LoginPending):
        login.start(tmp_path / 'base.db', '<p>ok</p>')


def test_ac6_cancel_and_an_expired_attempt_stop_pending(conn, attempt, monkeypatch):
    monkeypatch.setattr(login._current['attempt'], 'started', 0.0)  # pasaron los 10 minutos

    assert login.status(conn)['state'] == 'signed_out'

    login.cancel()
    signed_out = {'state': 'signed_out', 'email': None, 'plan': None, 'plan_usage': False, 'error': None}
    assert login.status(conn) == signed_out
