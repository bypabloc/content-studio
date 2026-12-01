"""Validación del ID token (spec 044, D-4): iss, aud, exp, nonce y firma, contra el JWKS del servidor falso."""

from __future__ import annotations

import time

import pytest

from content_studio.llm.chatgpt import id_token

from .fake_openai import CLIENT


def _check(fake, token: str, **overrides) -> dict:
    args = {'jwks_uri': f'{fake.url}/jwks', 'issuer': fake.url, 'client_id': CLIENT, 'nonce': 'n1'} | overrides
    return id_token.validate(token, **args)


def test_valid_token_returns_its_claims(fake):
    assert _check(fake, fake.id_token('n1'))['sub'] == 'user-1'


@pytest.mark.parametrize(
    ('overrides', 'reason'),
    [({'issuer': 'https://otro'}, 'iss'), ({'client_id': 'otro'}, 'aud'), ({'nonce': 'n2'}, 'nonce'),
     ({'now': time.time() + 7200}, 'exp')],
)  # fmt: skip
def test_each_claim_is_checked(fake, overrides, reason):
    with pytest.raises(id_token.InvalidToken, match=reason):
        _check(fake, fake.id_token('n1'), **overrides)


def test_malformed_and_bad_signature_are_rejected(fake):
    with pytest.raises(id_token.InvalidToken, match='malformed'):
        _check(fake, 'no-es-un-jwt')
    fake.options = {'bad_signature': True}
    with pytest.raises(id_token.InvalidToken, match='signature'):
        _check(fake, fake.id_token('n1'))
