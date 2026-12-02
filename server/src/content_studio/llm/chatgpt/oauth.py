"""Sign in with ChatGPT para apps open source y locales (spec 044, D-1 a D-6; investigación §2.1).

Flujo: registro dinámico (`client_id=dynamic_agent_client` y `agent_name_hint` la primera vez, el `client_id` emitido
después), PKCE S256, callback HTTP en `127.0.0.1`, canje con el `client_id` que llega en el callback, ID token
validado y el plan solo si el scope trae `chatgpt.tokens.use.direct`. El access dura 1 h y el refresh rota: se guarda
el par nuevo antes de usarlo, con el refresh serializado entre procesos (`store.refreshing`).
"""

from __future__ import annotations

import base64
import hashlib
import http.server
import json
import secrets
import sqlite3
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass, field

from content_studio.llm.chatgpt import id_token, store
from content_studio.llm.client import LlmError

ISSUER = 'https://auth.openai.com'
RESOURCE = 'https://api.openai.com/v1'
SCOPE = 'openid profile email offline_access resource.invoke chatgpt.tokens.use.direct'
PLAN_SCOPE = 'chatgpt.tokens.use.direct'
DYNAMIC = 'dynamic_agent_client'
AGENT_NAME = 'Content Studio'
PORT = 1455
ATTEMPT_SECONDS = 600.0
REFRESH_MARGIN = 300.0
TERMINAL = {'invalid_grant', 'invalid_refresh_token', 'token_expired', 'refresh_token_expired'}
TERMINAL |= {'refresh_token_invalidated', 'refresh_token_reused'}
_discovery: dict[str, dict] = {}


class OAuthError(RuntimeError):
    """Un login que no se completó; `code` es estable para la API (`access_denied`, `state_mismatch`…)."""

    def __init__(self, code: str) -> None:
        """Guarda el código."""
        super().__init__(code)
        self.code = code


def endpoints() -> dict:
    """El documento OIDC del emisor (authorize, token, jwks y revocación), cacheado."""
    if ISSUER not in _discovery:
        _discovery[ISSUER] = _get(f'{ISSUER}/.well-known/openid-configuration')
    return _discovery[ISSUER]


def _get(url: str) -> dict:
    request = urllib.request.Request(url, headers={'User-Agent': 'content-studio'})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read())


def _post_form(url: str, data: dict) -> tuple[int, dict]:
    body = urllib.parse.urlencode(data).encode()
    headers = {'Content-Type': 'application/x-www-form-urlencoded', 'User-Agent': 'content-studio'}
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=body, headers=headers), timeout=30) as response:
            return response.status, json.loads(response.read() or b'{}')
    except urllib.error.HTTPError as error:
        try:
            return error.code, json.loads(error.read() or b'{}')
        except ValueError:
            return error.code, {}


def challenge(verifier: str) -> str:
    """code_challenge S256 (RFC 7636 §4.2).

    >>> challenge('dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk')
    'E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM'
    """
    return base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b'=').decode()


@dataclass
class Attempt:
    """Un intento de login: verifier, state y nonce nuevos, el redirect exacto y el client_id con que se pidió."""

    redirect: str
    client_id: str = DYNAMIC
    verifier: str = field(default_factory=lambda: secrets.token_urlsafe(48))
    state: str = field(default_factory=lambda: secrets.token_urlsafe(32))
    nonce: str = field(default_factory=lambda: secrets.token_urlsafe(32))
    started: float = field(default_factory=time.monotonic)

    @property
    def expired(self) -> bool:
        """¿Pasaron los 10 minutos del intento?"""
        return time.monotonic() - self.started > ATTEMPT_SECONDS


def new_attempt(port: int, account: dict | None) -> Attempt:
    """Un intento para el puerto del listener; con un registro previo, su client_id emitido."""
    client = (account or {}).get('client_id') or DYNAMIC
    return Attempt(f'http://127.0.0.1:{port}/auth/callback', client)


def authorize_url(attempt: Attempt, host: str, account: dict | None = None) -> str:
    """La URL de autorización; `agent_name_hint` solo en el primer registro, `id_token_hint` al reautorizar."""
    query = {
        'client_id': attempt.client_id,
        'response_type': 'code',
        'redirect_uri': attempt.redirect,
        'scope': SCOPE,
        'resource': RESOURCE,
        'state': attempt.state,
        'nonce': attempt.nonce,
        'code_challenge': challenge(attempt.verifier),
        'code_challenge_method': 'S256',
        'ext_agent_host_id': host,
    }
    if attempt.client_id == DYNAMIC:
        query['agent_name_hint'] = AGENT_NAME
    elif (account or {}).get('id_token'):
        query['id_token_hint'] = account['id_token']  # type: ignore[index]
    return f'{endpoints()["authorization_endpoint"]}?{urllib.parse.urlencode(query)}'


def _plan(claims: dict) -> str | None:
    auth = claims.get('https://api.openai.com/auth') or {}
    return auth.get('chatgpt_plan_type') or claims.get('chatgpt_plan_type')


def _record(tokens: dict, claims: dict, client_id: str) -> dict:
    scopes = str(tokens.get('scope', '')).split()
    now = time.time()
    return {
        'client_id': client_id,
        'subject': claims.get('sub'),
        'email': claims.get('email'),
        'plan': _plan(claims),
        'id_token': tokens.get('id_token'),
        'access_token': tokens['access_token'],
        'refresh_token': tokens.get('refresh_token'),
        'expires_at': now + float(tokens.get('expires_in', 3600)),
        'earliest_refresh_at': tokens.get('earliest_refresh_at'),
        'scopes': scopes,
        'plan_usage': PLAN_SCOPE in scopes,
        'state': 'signed_in',
    }


def complete(conn: sqlite3.Connection, attempt: Attempt, query: dict) -> dict:
    """Valida el callback, canjea el code, valida el ID token y guarda el registro (AC-2, AC-3)."""
    if query.get('state') != attempt.state:
        raise OAuthError('state_mismatch')
    if query.get('error'):
        raise OAuthError(str(query['error']))
    issued = query.get('client_id')
    if attempt.client_id == DYNAMIC and not issued:
        raise OAuthError('registration_incomplete')
    if attempt.client_id != DYNAMIC and issued and issued != attempt.client_id:
        raise OAuthError('client_mismatch')
    client_id = issued or attempt.client_id
    status, tokens = _post_form(endpoints()['token_endpoint'], {
        'grant_type': 'authorization_code', 'client_id': client_id, 'code': query.get('code', ''),
        'code_verifier': attempt.verifier, 'redirect_uri': attempt.redirect, 'resource': RESOURCE,
    })  # fmt: skip
    if status != 200 or 'access_token' not in tokens:
        raise OAuthError(str(tokens.get('error') or 'token_exchange_failed'))
    try:
        claims = id_token.validate(
            str(tokens.get('id_token', '')), endpoints()['jwks_uri'], ISSUER, client_id, attempt.nonce
        )
    except id_token.InvalidToken as error:
        raise OAuthError(f'id_token_{error}') from error
    record = _record(tokens, claims, client_id)
    store.keep_previous(conn, record['subject'])  # spec 058: otra persona deja la anterior guardada
    store.save(conn, record)
    return record


def access_token(conn: sqlite3.Connection) -> str:
    """El access vigente; si vence en menos de 5 min, refresca una sola vez entre procesos (AC-4)."""
    record = store.load(conn)
    if not record or not record.get('access_token'):
        raise LlmError('llm_not_logged_in')
    if record['expires_at'] - time.time() > REFRESH_MARGIN:
        return str(record['access_token'])
    with store.refreshing(conn):
        record = store.load(conn) or {}
        if record.get('access_token') and record['expires_at'] - time.time() > REFRESH_MARGIN:
            return str(record['access_token'])  # otro proceso ya refrescó
        return str(refresh(conn, record)['access_token'])


def refresh(conn: sqlite3.Connection, record: dict) -> dict:
    """Canjea el refresh y guarda el par rotado antes de devolverlo; uno terminal deja la sesión vencida."""
    if not record.get('refresh_token'):
        raise LlmError('llm_not_logged_in')
    status, tokens = _post_form(endpoints()['token_endpoint'], {
        'grant_type': 'refresh_token', 'client_id': record['client_id'], 'refresh_token': record['refresh_token'],
        'resource': RESOURCE,
    })  # fmt: skip
    if status != 200 or 'access_token' not in tokens:
        if tokens.get('error') in TERMINAL or status in (400, 401):
            store.clear_tokens(conn, 'expired')
            raise LlmError('llm_not_logged_in')
        raise LlmError('llm_provider_failed', [f'refresh {status}'])
    scopes = str(tokens.get('scope') or ' '.join(record.get('scopes', []))).split()
    fresh = {
        **record,
        'access_token': tokens['access_token'],
        'refresh_token': tokens.get('refresh_token', record['refresh_token']),
        'expires_at': time.time() + float(tokens.get('expires_in', 3600)),
        'scopes': scopes,
        'plan_usage': PLAN_SCOPE in scopes,
    }
    store.save(conn, fresh)
    return fresh


def logout(conn: sqlite3.Connection) -> None:
    """Revoca el refresh (si se puede) y borra los tokens; conserva el client_id y el host id."""
    record = store.load(conn) or {}
    revocation = endpoints().get('revocation_endpoint')
    if record.get('refresh_token') and revocation:
        _post_form(revocation, {'token': record['refresh_token'], 'token_type_hint': 'refresh_token',
                                'client_id': record.get('client_id', '')})  # fmt: skip
    store.clear_tokens(conn)


class Listener:
    """El callback en `127.0.0.1`: un solo pedido a `/auth/callback`, en un hilo, con la página que dé `respond`."""

    def __init__(self, port: int, respond: Callable[[dict], str]) -> None:
        """`port` 0 elige uno libre; `respond` recibe los parámetros del callback, canjea y devuelve el HTML."""
        listener = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self) -> None:  # noqa: N802
                parsed = urllib.parse.urlsplit(self.path)
                if parsed.path != '/auth/callback':
                    self.send_error(404)
                    return
                query = dict(urllib.parse.parse_qsl(parsed.query))
                html = respond(query)  # canjea antes de responder: la página dice cómo terminó
                listener.query = query
                body = html.encode('utf-8')
                self.send_response(200)
                self.send_header('Content-Type', 'text/html; charset=utf-8')
                self.send_header('Content-Length', str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args: object) -> None:  # noqa: D102
                pass

        self.query: dict | None = None
        self.server = http.server.HTTPServer(('127.0.0.1', port), Handler)
        self.port = int(self.server.server_address[1])
        self.server.timeout = 1
        self._thread = threading.Thread(target=self._serve, daemon=True)
        self._thread.start()

    def _serve(self) -> None:
        deadline = time.monotonic() + ATTEMPT_SECONDS
        while self.query is None and time.monotonic() < deadline and self.server.socket.fileno() != -1:
            self.server.handle_request()

    def close(self) -> None:
        """Deja de escuchar."""
        self.server.server_close()
