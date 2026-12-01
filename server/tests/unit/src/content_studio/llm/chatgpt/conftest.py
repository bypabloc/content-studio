"""Fixtures de Sign in with ChatGPT: la base temporal y el servidor OAuth falso como emisor."""

from __future__ import annotations

import pytest

from content_studio.db import connection, schema
from content_studio.llm.chatgpt import id_token, oauth

from .fake_openai import FakeOpenAI


@pytest.fixture
def conn(tmp_path):
    db = connection.connect(tmp_path / 'base.db')
    schema.migrate(db)
    yield db
    db.close()


@pytest.fixture
def fake(monkeypatch):
    server = FakeOpenAI()
    monkeypatch.setattr(oauth, 'ISSUER', server.url)
    monkeypatch.setattr(oauth, '_discovery', {})
    monkeypatch.setattr(id_token, '_jwks', {})
    yield server
    server.close()
