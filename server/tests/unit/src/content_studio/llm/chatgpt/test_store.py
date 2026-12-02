"""El registro de ChatGPT cifrado con DPAPI (spec 044, AC-3)."""

from __future__ import annotations

import sys

import pytest

from content_studio.db import settings
from content_studio.llm.chatgpt import store

pytestmark = pytest.mark.skipif(sys.platform != 'win32', reason='DPAPI solo existe en Windows')


def test_ac3_account_is_encrypted(conn):
    store.save(conn, {'client_id': 'oaiapp_test', 'access_token': 'tok-secreto-123', 'state': 'signed_in'})

    raw = settings.get(conn, store.KEY)
    assert isinstance(raw, str) and 'tok-secreto-123' not in raw
    assert store.load(conn)['access_token'] == 'tok-secreto-123'


def test_ac3_unreadable_blob_counts_as_no_account(conn):
    settings.set_value(conn, store.KEY, 'bm8tZXMtZHBhcGk=')

    assert store.load(conn) is None


def test_clear_tokens_keeps_identity(conn):
    store.save(conn, {'client_id': 'c', 'subject': 's', 'email': 'e', 'plan': 'plus', 'access_token': 'a'})

    store.clear_tokens(conn, 'expired')

    assert store.load(conn) == {'client_id': 'c', 'subject': 's', 'email': 'e', 'plan': 'plus', 'state': 'expired'}


def _account(subject, email):
    return {
        'client_id': f'c-{subject}',
        'subject': subject,
        'email': email,
        'access_token': f'tok-{subject}',
        'state': 'signed_in',
    }


def test_ac4_login_keeps_the_previous(conn):
    """Spec 058, AC-4: la cuenta de otra persona pasa a guardadas; volver a entrar con la misma no duplica."""
    store.save(conn, _account('a', 'a@example.com'))
    store.keep_previous(conn, 'b')
    store.save(conn, _account('b', 'b@example.com'))
    store.keep_previous(conn, 'b')

    assert [item['subject'] for item in store.saved(conn)] == ['a']
    assert store.accounts(conn) == [
        {'subject': 'b', 'email': 'b@example.com', 'plan': None, 'state': 'signed_in', 'active': True},
        {'subject': 'a', 'email': 'a@example.com', 'plan': None, 'state': 'signed_in', 'active': False},
    ]
    assert 'tok-a' not in str(settings.get(conn, store.SAVED_KEY))


def test_ac4_switch_and_forget(conn):
    """switch intercambia la activa; forget borra una guardada; una que no está es LookupError o False."""
    store.save(conn, _account('a', 'a@example.com'))
    store.keep_previous(conn, 'b')
    store.save(conn, _account('b', 'b@example.com'))

    store.switch(conn, 'a')

    assert store.load(conn)['access_token'] == 'tok-a'
    assert [item['subject'] for item in store.saved(conn)] == ['b']
    with pytest.raises(LookupError):
        store.switch(conn, 'z')
    assert store.forget(conn, 'b') is True and store.forget(conn, 'b') is False
    assert store.accounts(conn) == [
        {'subject': 'a', 'email': 'a@example.com', 'plan': None, 'state': 'signed_in', 'active': True}
    ]
