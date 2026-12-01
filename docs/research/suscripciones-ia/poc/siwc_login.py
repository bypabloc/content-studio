"""Login interactivo de Sign in with ChatGPT: `uv run python docs/research/suscripciones-ia/poc/siwc_login.py`.

Abre el navegador del sistema, recibe el callback en `127.0.0.1:1455`, canjea el code con PKCE (el client_id emitido
llega en el callback) y deja los tokens cifrados para los escenarios de `siwc.py`.
"""

from __future__ import annotations

import http.server
import json
import secrets
import sys
import time
import urllib.parse
import webbrowser

import pkce
import siwc


class _Callback(http.server.BaseHTTPRequestHandler):
    query: dict = {}

    def do_GET(self) -> None:  # noqa: N802
        parsed = urllib.parse.urlsplit(self.path)
        if parsed.path != '/auth/callback':
            self.send_error(404)
            return
        _Callback.query = dict(urllib.parse.parse_qsl(parsed.query))
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write('<p>Listo: puedes cerrar esta pestaña y volver a Content Studio.</p>'.encode())

    def log_message(self, *args: object) -> None:  # noqa: D102
        pass


def login(timeout: float = 600) -> int:
    """El flujo completo con el navegador del sistema; deja los tokens cifrados para los escenarios."""
    verifier, state, nonce = pkce.new_verifier(), secrets.token_urlsafe(24), secrets.token_urlsafe(24)
    server = http.server.HTTPServer(('127.0.0.1', 1455), _Callback)
    server.timeout = 2
    webbrowser.open(siwc.authorize_url(verifier, state, nonce))
    print('browser opened; waiting for the callback on 127.0.0.1:1455', file=sys.stderr)
    deadline = time.monotonic() + timeout
    while not _Callback.query and time.monotonic() < deadline:
        server.handle_request()
    server.server_close()
    query = _Callback.query
    if query.get('state') != state or 'code' not in query:
        print(f'login failed: {query.get("error", "no callback")}', file=sys.stderr)
        return 1
    client_id = query.get('client_id', 'dynamic_agent_client')
    status, text = siwc.http(
        siwc.TOKEN,
        data={
            'grant_type': 'authorization_code',
            'client_id': client_id,
            'code': query['code'],
            'code_verifier': verifier,
            'redirect_uri': siwc.REDIRECT,
            'resource': siwc.API,
        },
    )
    if status != 200:
        print(f'token exchange failed: {status} {text[:300]}', file=sys.stderr)
        return 1
    tokens = json.loads(text)
    siwc.save({**tokens, 'client_id': client_id, 'obtained_at': time.time()})
    print(
        json.dumps(
            {'client_id_prefix': client_id[:7], 'scope': tokens.get('scope'), 'expires_in': tokens.get('expires_in')}
        )
    )
    return 0


if __name__ == '__main__':
    sys.exit(login())
