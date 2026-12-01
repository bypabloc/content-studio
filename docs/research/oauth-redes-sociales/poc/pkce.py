"""PKCE (RFC 7636): verificador, desafío S256 y el vector de prueba del apéndice B."""

from __future__ import annotations

import base64
import hashlib
import secrets


def b64url(raw: bytes) -> str:
    """Base64url sin relleno, como lo exige RFC 7636 §3.

    >>> b64url(bytes([255, 254]))
    '__4'
    """
    return base64.urlsafe_b64encode(raw).rstrip(b'=').decode('ascii')


def new_verifier() -> str:
    """43 caracteres de [A-Za-z0-9-._~] a partir de 32 bytes aleatorios (el mínimo de la RFC)."""
    return b64url(secrets.token_bytes(32))


def challenge(verifier: str) -> str:
    """code_challenge = BASE64URL(SHA256(verifier)).

    Vector del apéndice B de RFC 7636:

    >>> challenge('dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk')
    'E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM'
    """
    return b64url(hashlib.sha256(verifier.encode('ascii')).digest())


def challenge_hex(verifier: str) -> str:
    """Variante de TikTok para escritorio: su documentación pide el SHA-256 en hexadecimal, no en base64url.

    Hay que confirmarlo con una app real: si TikTok sigue RFC 7636, el canje falla con este valor.

    >>> challenge_hex('dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk')[:16]
    '13d31e961a1ad8ec'
    """
    return hashlib.sha256(verifier.encode('ascii')).hexdigest()
