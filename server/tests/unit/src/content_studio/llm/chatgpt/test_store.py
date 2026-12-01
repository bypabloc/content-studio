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
