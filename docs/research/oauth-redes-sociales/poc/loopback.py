"""Cliente de escritorio: autorización con redirect loopback, PKCE y state (RFC 8252 §7.3 y §8.9).

La app abre un listener de un solo uso en 127.0.0.1 con un puerto que elige el sistema, manda el navegador del
sistema (nunca un WebView embebido: Google lo bloquea y RFC 8252 §8.12 lo desaconseja) a /authorize, recibe el code en
/callback, comprueba el state y canjea el code con el code_verifier.
"""

from __future__ import annotations

import json
import secrets
import threading
from collections.abc import Callable
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import Request, urlopen

from pkce import challenge, new_verifier

DONE_PAGE = b'<html><body>Listo: vuelve a Content Studio.</body></html>'


def post_form(url: str, fields: dict[str, str]) -> tuple[int, dict]:
    """POST application/x-www-form-urlencoded; devuelve (status, json) también en 4xx."""
    req = Request(url, data=urlencode(fields).encode(), method='POST')
    req.add_header('Content-Type', 'application/x-www-form-urlencoded')
    try:
        with urlopen(req, timeout=10) as resp:
            return resp.status, json.loads(resp.read() or b'{}')
    except HTTPError as err:
        return err.code, json.loads(err.read() or b'{}')


def wait_for_code(open_browser: Callable[[str], None], build_url: Callable[[str], str]) -> dict[str, str]:
    """Abre el listener, lanza el navegador con la URL que arma build_url(redirect) y espera un solo /callback."""
    result: dict[str, str] = {}

    class Callback(BaseHTTPRequestHandler):
        def log_message(self, *args: object) -> None:  # noqa: D102 (silencio)
            pass

        def do_GET(self) -> None:  # noqa: N802, D102
            url = urlsplit(self.path)
            if url.path != '/callback':
                self.send_response(404)
                self.end_headers()
                return
            result.update({k: v[0] for k, v in parse_qs(url.query).items()})
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(DONE_PAGE)

    server = HTTPServer(('127.0.0.1', 0), Callback)
    server.timeout = 120  # el usuario tiene 2 min para iniciar sesión
    redirect = f'http://127.0.0.1:{server.server_port}/callback'
    worker = threading.Thread(target=server.handle_request)
    worker.start()
    open_browser(build_url(redirect))
    worker.join()
    server.server_close()
    return {**result, 'redirect_uri': redirect}


def authorize(base: str, client_id: str, scope: str, open_browser: Callable[[str], None]) -> tuple[int, dict]:
    """Flujo completo: devuelve el (status, json) del canje en /token."""
    verifier, state = new_verifier(), secrets.token_urlsafe(16)

    def build(redirect: str) -> str:
        query = {
            'response_type': 'code',
            'client_id': client_id,
            'redirect_uri': redirect,
            'scope': scope,
            'state': state,
            'code_challenge': challenge(verifier),
            'code_challenge_method': 'S256',
        }
        return f'{base}/authorize?{urlencode(query)}'

    got = wait_for_code(open_browser, build)
    if got.get('state') != state:
        return 400, {'error': 'state_mismatch'}
    return post_form(
        f'{base}/token',
        {
            'grant_type': 'authorization_code',
            'code': got['code'],
            'redirect_uri': got['redirect_uri'],
            'client_id': client_id,
            'code_verifier': verifier,
        },
    )


def refresh(base: str, client_id: str, token: str) -> tuple[int, dict]:
    """Renueva el access token; con rotación, el refresh viejo deja de servir y hay que guardar el nuevo."""
    return post_form(f'{base}/token', {'grant_type': 'refresh_token', 'refresh_token': token, 'client_id': client_id})
