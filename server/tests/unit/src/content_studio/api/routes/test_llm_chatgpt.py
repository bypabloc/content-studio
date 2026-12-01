"""Rutas de Sign in with ChatGPT contra el servidor OAuth falso (spec 044, AC-6)."""

from __future__ import annotations

import sys
import urllib.request
from contextlib import closing

import pytest

from content_studio.db import connection
from content_studio.llm.chatgpt import id_token, login, oauth, store
from server.tests.unit.src.content_studio.llm.chatgpt.fake_openai import FakeOpenAI

pytestmark = pytest.mark.skipif(sys.platform != 'win32', reason='DPAPI solo existe en Windows')
TOKENS = ('access_token', 'refresh_token', 'id_token')


@pytest.fixture
def fake(monkeypatch):
    server = FakeOpenAI()
    monkeypatch.setattr(oauth, 'ISSUER', server.url)
    monkeypatch.setattr(oauth, '_discovery', {})
    monkeypatch.setattr(oauth, 'PORT', 0)  # el 1455 puede estar en uso en este equipo
    monkeypatch.setattr(id_token, '_jwks', {})
    login.cancel()
    yield server
    login.cancel()
    server.close()


def _status(api) -> dict:
    found = api.client.get('/llm/chatgpt/status', headers=api.headers)
    assert found.status_code == 200
    assert not any(name in found.text for name in TOKENS)
    return found.json()


def test_ac6_login_returns_auth_url_and_listens(api, fake):
    assert _status(api)['state'] == 'signed_out'

    started = api.client.post('/llm/chatgpt/login', headers={**api.headers, 'Accept-Language': 'en'})

    assert started.status_code == 200
    assert _status(api)['state'] == 'pending'
    with urllib.request.urlopen(started.json()['auth_url'], timeout=30) as page:  # el navegador sigue el redirect
        assert 'Signed in with ChatGPT' in page.read().decode()
    found = _status(api)
    assert found == {'state': 'signed_in', 'email': 'persona@example.com', 'plan': 'plus', 'plan_usage': True,
                     'error': None}  # fmt: skip
    providers = api.client.get('/llm/providers', headers=api.headers).json()
    chatgpt = next(item for item in providers if item['id'] == 'chatgpt')
    assert chatgpt['logged_in'] is True and chatgpt['plan_usage'] is True and chatgpt['experimental'] is True


def test_ac6_second_login_conflicts(api, fake):
    assert api.client.post('/llm/chatgpt/login', headers=api.headers).status_code == 200

    again = api.client.post('/llm/chatgpt/login', headers=api.headers)

    assert again.status_code == 409
    assert again.json()['code'] == 'chatgpt_login_pending'


def test_ac6_denied_login_reports_the_code(api, fake):
    fake.options = {'deny': True}
    url = api.client.post('/llm/chatgpt/login', headers=api.headers).json()['auth_url']

    urllib.request.urlopen(url, timeout=30).read()

    expected = {'state': 'signed_out', 'email': None, 'plan': None, 'plan_usage': False, 'error': 'access_denied'}
    assert _status(api) == expected


def test_ac6_expired_state(api, fake):
    with closing(connection.connect(api.tmp / 'base.db')) as conn:
        store.save(conn, {'client_id': 'oaiapp_test', 'email': 'persona@example.com', 'state': 'expired'})

    assert _status(api) == {'state': 'expired', 'email': None, 'plan': None, 'plan_usage': False, 'error': None}


def test_ac6_logout(api, fake):
    url = api.client.post('/llm/chatgpt/login', headers=api.headers).json()['auth_url']
    urllib.request.urlopen(url, timeout=30).read()

    out = api.client.delete('/llm/chatgpt/login', headers=api.headers)

    assert out.status_code == 200 and out.json()['state'] == 'signed_out'
    assert len(fake.revoked) == 1
    assert _status(api)['state'] == 'signed_out'
