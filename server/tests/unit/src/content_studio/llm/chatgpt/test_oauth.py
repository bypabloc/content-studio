"""Sign in with ChatGPT contra un servidor OAuth falso (spec 044, AC-1, AC-2 y AC-4)."""

from __future__ import annotations

import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request

import pytest

from content_studio.llm.chatgpt import oauth, store
from content_studio.llm.client import LlmError

windows = pytest.mark.skipif(sys.platform != 'win32', reason='DPAPI solo existe en Windows')


def _query(url: str) -> dict:
    return dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query))


def test_ac1_first_registration_url(conn, fake):
    attempt = oauth.new_attempt(1455, None)
    query = _query(oauth.authorize_url(attempt, store.host_id(conn)))

    assert query['client_id'] == 'dynamic_agent_client'
    assert query['agent_name_hint'] == 'Content Studio'
    assert query['redirect_uri'] == 'http://127.0.0.1:1455/auth/callback'
    assert query['response_type'] == 'code'
    assert query['resource'] == 'https://api.openai.com/v1'
    assert set(query['scope'].split()) >= {'openid', 'offline_access', 'resource.invoke', 'chatgpt.tokens.use.direct'}
    assert query['code_challenge_method'] == 'S256'
    assert query['code_challenge'] == oauth.challenge(attempt.verifier)
    assert len(query['state']) >= 32 and len(query['nonce']) >= 32
    assert query['ext_agent_host_id'].startswith('urn:uuid:')
    assert 'id_token_hint' not in query


def test_ac1_reauthorization_url(conn, fake):
    account = {'client_id': 'oaiapp_test', 'id_token': 'previo'}
    query = _query(oauth.authorize_url(oauth.new_attempt(1455, account), store.host_id(conn), account))

    assert query['client_id'] == 'oaiapp_test'
    assert query['id_token_hint'] == 'previo'
    assert 'agent_name_hint' not in query


def test_ac1_host_id_is_stable(conn):
    first = store.host_id(conn)

    assert first.startswith('urn:uuid:')
    assert store.host_id(conn) == first


def _login(conn, fake) -> tuple[dict | None, Exception | None]:
    """Listener real en un puerto libre; el «navegador» sigue la redirección del authorize falso."""
    result: dict = {}
    done = threading.Event()
    attempt_box: list = []

    def respond(query: dict) -> str:
        try:
            result['record'] = oauth.complete(conn, attempt_box[0], query)
        except Exception as error:  # noqa: BLE001 - el test mira cuál
            result['error'] = error
        done.set()
        return '<p>ok</p>'

    listener = oauth.Listener(0, respond)
    attempt = oauth.new_attempt(listener.port, store.load(conn))
    attempt_box.append(attempt)
    try:
        with urllib.request.urlopen(oauth.authorize_url(attempt, store.host_id(conn)), timeout=30) as page:
            assert page.read() == b'<p>ok</p>'
        assert done.wait(30)
    finally:
        listener.close()
    return result.get('record'), result.get('error')


@windows
def test_ac2_full_login_with_fake_server(conn, fake):
    record, error = _login(conn, fake)

    assert error is None
    assert record['client_id'] == 'oaiapp_test'
    assert record['plan'] == 'plus' and record['plan_usage'] is True
    assert store.load(conn)['access_token'] == record['access_token']


@windows
@pytest.mark.parametrize(
    ('option', 'code'),
    [
        ({'state': 'otro'}, 'state_mismatch'),
        ({'deny': True}, 'access_denied'),
        ({'bad_signature': True}, 'id_token_signature'),
        ({'nonce': 'otro'}, 'id_token_nonce'),
    ],
    ids=['test_ac2_rejects_wrong_state', 'test_ac2_access_denied_stops', 'test_ac2_bad_signature_rejected',
         'test_ac2_wrong_nonce_rejected'],
)  # fmt: skip
def test_ac2_login_rejections(conn, fake, option, code):
    fake.options = option
    record, error = _login(conn, fake)

    assert record is None
    assert isinstance(error, oauth.OAuthError) and error.code == code
    assert store.load(conn) is None


@windows
def test_ac2_without_plan_scope(conn, fake):
    fake.options = {'scope': 'openid profile email offline_access resource.invoke'}
    record, _ = _login(conn, fake)

    assert record['plan_usage'] is False


def _signed_in(conn, fake, expires_in: float) -> dict:
    fake.options = {'expires_in': expires_in}
    record, _ = _login(conn, fake)
    fake.options = {}
    return record


@windows
def test_ac4_refresh_when_close_to_expiry(conn, fake):
    record = _signed_in(conn, fake, 60)

    token = oauth.access_token(conn)

    assert token != record['access_token']
    assert fake.refreshes == 1
    assert oauth.access_token(conn) == token  # ya vigente: sin otro refresh
    assert fake.refreshes == 1


@windows
def test_ac4_refresh_saves_before_use(conn, fake, monkeypatch):
    record = _signed_in(conn, fake, 60)
    saved: list[str] = []
    original = store.save
    monkeypatch.setattr(store, 'save', lambda db, fresh: (saved.append(fresh['access_token']), original(db, fresh)))

    token = oauth.access_token(conn)

    assert saved == [token]
    assert store.load(conn)['refresh_token'] != record['refresh_token']


# Cada proceso espera la misma hora de inicio y pide el access; imprime el que obtuvo.
CHILD = """
import sys, time
from pathlib import Path
from content_studio.db import connection
from content_studio.llm.chatgpt import oauth
oauth.ISSUER = sys.argv[2]
while time.time() < float(sys.argv[3]):
    time.sleep(0.01)
print(oauth.access_token(connection.connect(Path(sys.argv[1]))))
"""


@windows
def test_ac4_two_processes_refresh_once(conn, fake, tmp_path):
    _signed_in(conn, fake, 60)
    fake.options = {'refresh_delay': 0.5}
    start = str(time.time() + 3)
    args = [sys.executable, '-c', CHILD, str(tmp_path / 'base.db'), fake.url, start]
    children = [subprocess.Popen(args, stdout=subprocess.PIPE, text=True) for _ in '12']
    tokens = {child.communicate(timeout=60)[0].strip() for child in children}

    assert [child.returncode for child in children] == [0, 0]
    assert fake.refreshes == 1
    assert len(tokens) == 1


@windows
def test_ac4_reused_refresh_expires_account(conn, fake):
    record = _signed_in(conn, fake, 60)
    fake.refresh_tokens[record['refresh_token']] = True  # otro cliente ya lo usó

    with pytest.raises(LlmError) as raised:
        oauth.access_token(conn)

    assert raised.value.code == 'llm_not_logged_in'
    assert store.load(conn)['state'] == 'expired'
    assert 'access_token' not in store.load(conn)


@windows
def test_ac4_logout_revokes_and_keeps_client(conn, fake):
    record = _signed_in(conn, fake, 3600)

    oauth.logout(conn)

    assert fake.revoked == [record['refresh_token']]
    kept = store.load(conn)
    assert kept['client_id'] == 'oaiapp_test' and kept['state'] == 'signed_out'
    assert 'refresh_token' not in kept and 'access_token' not in kept
