"""Validar el ID token de Sign in with ChatGPT (spec 044, D-4): firma RS256 con el JWKS, iss, aud, exp y nonce.

`cryptography` (ya dependencia del server) se importa dentro de la función.
"""

from __future__ import annotations

import base64
import json
import time
import urllib.request

JWKS_SECONDS = 3600.0
_jwks: dict[str, tuple[float, list[dict]]] = {}


class InvalidToken(ValueError):
    """El ID token no es válido; el mensaje dice qué falló (sin el token)."""


def _b64(part: str) -> bytes:
    return base64.urlsafe_b64decode(part + '=' * (-len(part) % 4))


def keys(jwks_uri: str) -> list[dict]:
    """Las claves públicas del JWKS, con caché de una hora."""
    cached = _jwks.get(jwks_uri)
    if cached and time.monotonic() - cached[0] < JWKS_SECONDS:
        return cached[1]
    request = urllib.request.Request(jwks_uri, headers={'User-Agent': 'content-studio'})
    with urllib.request.urlopen(request, timeout=30) as response:
        found = json.loads(response.read()).get('keys', [])
    _jwks[jwks_uri] = (time.monotonic(), found)
    return found


def validate(token: str, jwks_uri: str, issuer: str, client_id: str, nonce: str, now: float | None = None) -> dict:
    """Los claims del token si la firma y los campos son válidos; si no, `InvalidToken`."""
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import padding, rsa

    try:
        head, body, signature = token.split('.')
        header, claims = json.loads(_b64(head)), json.loads(_b64(body))
    except ValueError as error:
        raise InvalidToken('malformed') from error
    if header.get('alg') != 'RS256':
        raise InvalidToken('alg')
    jwk = next((key for key in keys(jwks_uri) if key.get('kid') == header.get('kid')), None)
    if jwk is None:
        raise InvalidToken('kid')
    public = rsa.RSAPublicNumbers(int.from_bytes(_b64(jwk['e']), 'big'), int.from_bytes(_b64(jwk['n']), 'big'))
    try:
        public.public_key().verify(_b64(signature), f'{head}.{body}'.encode(), padding.PKCS1v15(), hashes.SHA256())
    except InvalidSignature as error:
        raise InvalidToken('signature') from error
    audience = claims.get('aud')
    if claims.get('iss') != issuer:
        raise InvalidToken('iss')
    if client_id not in (audience if isinstance(audience, list) else [audience]):
        raise InvalidToken('aud')
    if float(claims.get('exp', 0)) <= (now if now is not None else time.time()):
        raise InvalidToken('exp')
    if claims.get('nonce') != nonce:
        raise InvalidToken('nonce')
    return claims
