"""Proveedor OAuth simulado con las APIs de subida de las redes (sin red ni credenciales).

Reproduce, con las reglas de cada documentación, lo que una implementación real tiene que manejar:

* /authorize y /token: código de autorización con PKCE S256, redirect loopback registrado sin puerto fijo
  (RFC 8252 §7.3) y refresh con rotación y detección de reutilización (X, TikTok y Threads rotan).
* /upload: subida reanudable al estilo de YouTube (308 Resume Incomplete, Range y consulta de estado), con un fallo
  inyectado para probar la reanudación.
* /media y /media_publish: contenedor con estado al estilo de Instagram y Threads (IN_PROGRESS → FINISHED).
* /2/media/upload: subida por partes al estilo de X (initialize, append, finalize y GET ?command=STATUS).
* /quota: un 429 con Retry-After.
"""

from __future__ import annotations

import json
import secrets
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import parse_qs, urlencode, urlsplit

from pkce import challenge

CLIENTS = {'desktop-app': {'redirect': 'http://127.0.0.1/callback', 'public': True}}


class State:
    """Estado del proveedor: códigos, tokens, sesiones de subida y contenedores."""

    def __init__(self) -> None:
        """Arranca vacío; fail_next_chunk inyecta un 503 en el próximo PUT de subida."""
        self.codes: dict[str, dict] = {}
        self.access: set[str] = set()
        self.refresh: dict[str, dict] = {}
        self.sessions: dict[str, dict] = {}
        self.containers: dict[str, int] = {}
        self.media: dict[str, dict] = {}
        self.fail_next_chunk = False
        self.quota_hits = 0
        self.lock = threading.Lock()

    def issue(self, client_id: str, family: str | None = None) -> dict:
        """Un access token (1 h) y un refresh nuevo de la misma familia."""
        access, refresh = secrets.token_urlsafe(16), secrets.token_urlsafe(16)
        self.access.add(access)
        self.refresh[refresh] = {'client': client_id, 'family': family or refresh, 'used': False}
        return {'access_token': access, 'refresh_token': refresh, 'expires_in': 3600, 'token_type': 'bearer'}


def redirect_ok(registered: str, given: str) -> bool:
    """Loopback: mismo esquema, host y ruta; el puerto puede variar (RFC 8252 §7.3).

    >>> redirect_ok('http://127.0.0.1/callback', 'http://127.0.0.1:53111/callback')
    True
    >>> redirect_ok('http://127.0.0.1/callback', 'http://evil.example/callback')
    False
    """
    a, b = urlsplit(registered), urlsplit(given)
    return (a.scheme, a.hostname, a.path) == (b.scheme, b.hostname, b.path)


class Handler(BaseHTTPRequestHandler):
    """Rutas del proveedor simulado."""

    state: State

    def log_message(self, *args: Any) -> None:  # noqa: D102 (silencio)
        pass

    def reply(self, status: int, body: dict | None = None, headers: dict | None = None) -> None:
        """Responde JSON con las cabeceras dadas; antes vacía el cuerpo (en Windows, cerrar sin leerlo manda RST)."""
        self.body()
        data = json.dumps(body or {}).encode()
        self.send_response(status)
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def body(self) -> bytes:
        """El cuerpo crudo de la petición, leído una sola vez."""
        if not hasattr(self, '_raw'):
            self._raw = self.rfile.read(int(self.headers.get('Content-Length') or 0))
        return self._raw

    def form(self) -> dict[str, str]:
        """El cuerpo application/x-www-form-urlencoded o JSON como dict plano."""
        raw = self.body()
        if self.headers.get('Content-Type', '').startswith('application/json'):
            return json.loads(raw or b'{}')
        return {k: v[0] for k, v in parse_qs(raw.decode()).items()}

    def authorized(self) -> bool:
        """Bearer válido o 401."""
        token = self.headers.get('Authorization', '').removeprefix('Bearer ')
        if token in self.state.access:
            return True
        self.reply(401, {'error': 'invalid_token'})
        return False

    def do_GET(self) -> None:  # noqa: N802 (nombre de http.server)
        """authorize, me, quota, estado de contenedores y de media."""
        url = urlsplit(self.path)
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        if url.path == '/authorize':
            return self.authorize(q)
        if url.path == '/quota':
            self.state.quota_hits += 1
            if self.state.quota_hits == 1:
                return self.reply(429, {'error': 'rate_limited'}, {'Retry-After': '1'})
            return self.reply(200, {'ok': True})
        if not self.authorized():
            return None
        if url.path == '/me':
            return self.reply(200, {'id': 'user-1'})
        if url.path.startswith('/container/'):
            cid = url.path.rsplit('/', 1)[1]
            self.state.containers[cid] += 1
            done = self.state.containers[cid] >= 3
            return self.reply(200, {'id': cid, 'status_code': 'FINISHED' if done else 'IN_PROGRESS'})
        if url.path == '/2/media/upload' and q.get('command') == 'STATUS':
            mid = q['media_id']
            m = self.state.media[mid]
            m['polls'] += 1
            state = 'succeeded' if m['polls'] >= 2 else 'in_progress'
            return self.reply(200, {'data': {'id': mid, 'processing_info': {'state': state, 'check_after_secs': 0}}})
        return self.reply(404)

    def authorize(self, q: dict[str, str]) -> None:
        """Valida cliente, redirect y PKCE y redirige con code y state (lo que haría el navegador tras el login)."""
        client = CLIENTS.get(q.get('client_id', ''))
        if not client or not redirect_ok(client['redirect'], q.get('redirect_uri', '')):
            return self.reply(400, {'error': 'redirect_uri_mismatch'})
        if client['public'] and q.get('code_challenge_method') != 'S256':
            return self.reply(400, {'error': 'pkce_required'})
        code = secrets.token_urlsafe(12)
        self.state.codes[code] = {**q, 'used': False}
        target = q['redirect_uri'] + '?' + urlencode({'code': code, 'state': q.get('state', '')})
        self.send_response(302)
        self.send_header('Location', target)
        self.send_header('Content-Length', '0')
        self.end_headers()
        return None

    def do_POST(self) -> None:  # noqa: N802 (nombre de http.server)
        """token, inicio de subida, contenedores y media de X."""
        path = urlsplit(self.path).path
        if path == '/token':
            return self.token(self.form())
        if not self.authorized():
            return None
        if path == '/upload/videos':
            sid = secrets.token_hex(6)
            total = int(self.headers['X-Upload-Content-Length'])
            self.state.sessions[sid] = {'data': bytearray(), 'total': total}
            return self.reply(200, {}, {'Location': f'/upload/session/{sid}'})
        if path == '/media':
            cid = secrets.token_hex(6)
            self.state.containers[cid] = 0
            return self.reply(200, {'id': cid})
        if path == '/media_publish':
            cid = self.form().get('creation_id', '')
            if self.state.containers.get(cid, 0) < 3:
                return self.reply(400, {'error': {'message': 'Media ID is not available', 'code': 9007}})
            return self.reply(200, {'id': 'post-' + cid})
        return self.x_media(path)

    def x_media(self, path: str) -> None:
        """POST /2/media/upload/initialize, /{id}/append y /{id}/finalize."""
        parts = path.split('/')
        if path == '/2/media/upload/initialize':
            info = self.form()
            mid = secrets.token_hex(6)
            self.state.media[mid] = {'total': int(info['total_bytes']), 'segments': {}, 'polls': 0}
            return self.reply(200, {'data': {'id': mid}})
        if len(parts) == 6 and parts[5] in ('append', 'finalize'):
            m = self.state.media.get(parts[4])
            if m is None:
                return self.reply(404)
            if parts[5] == 'append':
                m['segments'][int(self.headers['X-Segment-Index'])] = self.body()
                return self.reply(204)
            size = sum(len(s) for s in m['segments'].values())
            if size != m['total']:
                return self.reply(400, {'errors': [{'message': f'got {size} of {m["total"]} bytes'}]})
            return self.reply(200, {'data': {'id': parts[4], 'processing_info': {'state': 'pending'}}})
        return self.reply(404)

    def token(self, f: dict[str, str]) -> None:
        """authorization_code con PKCE y refresh_token con rotación y detección de reuso."""
        with self.state.lock:
            if f.get('grant_type') == 'authorization_code':
                c = self.state.codes.get(f.get('code', ''))
                if not c or c['used'] or c['redirect_uri'] != f.get('redirect_uri'):
                    return self.reply(400, {'error': 'invalid_grant'})
                c['used'] = True
                if challenge(f.get('code_verifier', '')) != c['code_challenge']:
                    return self.reply(400, {'error': 'invalid_grant', 'error_description': 'PKCE mismatch'})
                return self.reply(200, self.state.issue(c['client_id']))
            if f.get('grant_type') == 'refresh_token':
                r = self.state.refresh.get(f.get('refresh_token', ''))
                if not r:
                    return self.reply(400, {'error': 'invalid_grant'})
                if r['used']:  # reuso: se revoca toda la familia (RFC 9700 §4.14.2)
                    for t in self.state.refresh.values():
                        if t['family'] == r['family']:
                            t['used'] = True
                    return self.reply(400, {'error': 'invalid_grant', 'error_description': 'refresh token reused'})
                r['used'] = True
                return self.reply(200, self.state.issue(r['client'], r['family']))
        return self.reply(400, {'error': 'unsupported_grant_type'})

    def do_PUT(self) -> None:  # noqa: N802 (nombre de http.server)
        """Un trozo de la subida reanudable (Content-Range) o la consulta de estado (bytes */total)."""
        sid = urlsplit(self.path).path.rsplit('/', 1)[1]
        s = self.state.sessions.get(sid)
        if s is None:
            return self.reply(404)
        rng = self.headers['Content-Range'].removeprefix('bytes ')
        chunk = self.body()
        span, total = rng.split('/')
        if span != '*':
            if self.state.fail_next_chunk:
                self.state.fail_next_chunk = False
                return self.reply(503, {'error': 'backend_error'})
            start = int(span.split('-')[0])
            if start != len(s['data']):
                return self.reply(400, {'error': 'bad offset'})
            s['data'] += chunk
        if len(s['data']) == int(total):
            return self.reply(201, {'id': 'video-' + sid, 'bytes': len(s['data'])})
        got = len(s['data'])
        return self.reply(308, {}, {'Range': f'bytes=0-{got - 1}'} if got else {})


def start() -> tuple[ThreadingHTTPServer, State, str]:
    """Arranca el proveedor en 127.0.0.1 con un puerto libre y devuelve el server, su estado y su URL base."""
    state = State()
    handler = type('BoundHandler', (Handler,), {'state': state})
    server = ThreadingHTTPServer(('127.0.0.1', 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, state, f'http://127.0.0.1:{server.server_port}'
