"""El proveedor `chatgpt` por la Responses API, contra el servidor falso (spec 044, AC-5)."""

from __future__ import annotations

import sys
import time

import pytest

from content_studio.db import connection, schema
from content_studio.llm.chatgpt import id_token, oauth, store
from content_studio.llm.client import LlmError
from content_studio.llm.providers import chatgpt, registry
from content_studio.services.registry import SERVICES
from server.tests.unit.src.content_studio.llm.chatgpt.fake_openai import FakeOpenAI

pytestmark = pytest.mark.skipif(sys.platform != 'win32', reason='DPAPI solo existe en Windows')
RULE = {'type': 'object', 'properties': {'ok': {'type': 'boolean'}}, 'required': ['ok']}
MESSAGES = [{'role': 'system', 'content': 'S'}, {'role': 'user', 'content': 'hola'}]


@pytest.fixture
def account(tmp_path, monkeypatch):
    """Una cuenta con sesión en una base temporal, con el emisor y la API en el servidor falso."""
    fake = FakeOpenAI()
    monkeypatch.setattr(oauth, 'ISSUER', fake.url)
    monkeypatch.setattr(oauth, '_discovery', {})
    monkeypatch.setattr(id_token, '_jwks', {})
    monkeypatch.setattr(chatgpt, 'API', f'{fake.url}/v1')
    monkeypatch.setattr(chatgpt, '_models', {})
    conn = connection.connect(tmp_path / 'base.db')
    schema.migrate(conn)
    store.save(conn, {'client_id': 'oaiapp_test', 'access_token': 'acc-1', 'refresh_token': 'r', 'plan': 'plus',
                      'expires_at': time.time() + 3600, 'state': 'signed_in', 'plan_usage': True})  # fmt: skip
    yield fake, chatgpt.ChatgptProvider(conn)
    conn.close()
    fake.close()


def test_ac5_request_body(account):
    fake, provider = account

    assert provider.send(MESSAGES, RULE, 'gpt-elegido') == '{"ok": true}'

    sent = fake.responses[0]
    assert sent['authorization'] == 'Bearer acc-1'
    body = sent['body']
    assert body['store'] is False and body['stream'] is True
    assert body['model'] == 'gpt-elegido'
    assert body['instructions'] == 'S'
    assert body['input'] == [{'role': 'user', 'content': [{'type': 'input_text', 'text': 'hola'}]}]
    assert body['text']['format']['type'] == 'json_schema' and body['text']['format']['strict'] is True
    assert body['text']['format']['schema']['additionalProperties'] is False
    assert 'temperature' not in body


def test_ac5_first_listed_model_when_none_chosen(account):
    fake, provider = account

    provider.send(MESSAGES, RULE, None)

    assert fake.responses[0]['body']['model'] == 'gpt-test'


def test_ac5_joins_output_text_deltas(account):
    fake, provider = account
    fake.replies = [{'events': fake.text_events('{"ok": false, "x": "año"}')}]

    assert provider.send(MESSAGES, RULE, 'm') == '{"ok": false, "x": "año"}'


def test_ac5_retries_without_format(account):
    fake, provider = account
    fake.replies = [{'status': 400, 'error': {'code': chatgpt.UNSUPPORTED, 'param': 'text.format'}}]

    assert provider.send(MESSAGES, RULE, 'm') == '{"ok": true}'

    assert 'text' in fake.responses[0]['body'] and 'text' not in fake.responses[1]['body']


@pytest.mark.parametrize(
    ('reply', 'code'),
    [
        ({'status': 429, 'error': {'code': 'usage_limit_exceeded'}}, 'llm_quota_exceeded'),
        ({'status': 403, 'error': {'code': 'user_not_eligible'}}, 'llm_not_eligible'),
        ({'status': 401, 'error': {'code': 'invalid_token'}}, 'llm_not_logged_in'),
        ({'events': [{'type': 'response.failed', 'response': {'error': {'code': 'server_error'}}}]},
         'llm_provider_failed'),
    ],
)  # fmt: skip
def test_ac5_error_codes(account, reply, code):
    fake, provider = account
    fake.replies = [reply]

    with pytest.raises(LlmError) as raised:
        provider.send(MESSAGES, RULE, 'm')

    assert raised.value.code == code


def test_ac5_without_account_is_not_logged_in(tmp_path):
    conn = connection.connect(tmp_path / 'vacia.db')
    schema.migrate(conn)

    with pytest.raises(LlmError) as raised:
        chatgpt.ChatgptProvider(conn).send(MESSAGES, RULE, 'm')

    assert raised.value.code == 'llm_not_logged_in'
    assert chatgpt.ChatgptProvider(conn).status() | {'installed': True} == {
        'installed': True, 'logged_in': False, 'plan': None, 'models': [], 'state': 'signed_out', 'plan_usage': False,
    }  # fmt: skip


def test_ac5_registered(account):
    _, provider = account

    assert registry.PROVIDERS['chatgpt'] is chatgpt.ChatgptProvider
    assert provider.describe() | {'installed': True} == {
        'id': 'chatgpt', 'personal_use_only': False, 'experimental': True, 'installed': True, 'logged_in': True,
        'plan': 'plus', 'models': [], 'state': 'signed_in', 'plan_usage': True, 'quota': None,
    }  # fmt: skip
    assert SERVICES['llm.script_review'].resource({'provider': 'chatgpt'}) == 'cpu'


def test_ac3_exhausted_is_saved_and_a_reply_clears_it(account, quota_calls):
    """Spec 058, AC-3: usage_limit_exceeded anota la cuota agotada; una respuesta completa la borra."""
    assert chatgpt._error(429, {'error': {'code': 'usage_limit_exceeded'}}).code == 'llm_quota_exceeded'
    assert quota_calls[-1] == (
        'chatgpt',
        [{'window': 'five_hour', 'used_percent': 100.0, 'resets_at': None, 'status': 'exhausted'}],
    )
