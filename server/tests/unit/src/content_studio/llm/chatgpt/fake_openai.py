"""Servidor OAuth falso de OpenAI para los tests de Sign in with ChatGPT (spec 044, fase 1).

OIDC discovery, authorize (redirige al callback con `client_id=oaiapp_test`), token con PKCE y rotación del refresh,
JWKS con una clave RSA del test, revocación y la Responses API (`/v1/responses` en SSE y `/v1/models`).
`options` cambia el comportamiento de un test; `replies` encola las respuestas de `/v1/responses`.
"""

from __future__ import annotations

import base64
import hashlib
import http.server
import json
import secrets
import threading
import time
import urllib.parse

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa

CLIENT = 'oaiapp_test'
SCOPE = 'openid profile email offline_access resource.invoke chatgpt.tokens.use.direct'


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b'=').decode()


def _int(value: int) -> str:
    return _b64(value.to_bytes((value.bit_length() + 7) // 8, 'big'))


class FakeOpenAI:
    """Arranca en un puerto libre; `url` es el emisor."""

    def __init__(self) -> None:
        """Clave del JWKS, otra para firmar mal y el estado de códigos y refresh."""
        self.key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        self.other = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        self.options: dict = {}
        self.codes: dict[str, dict] = {}
        self.refresh_tokens: dict[str, bool] = {}  # refresh -> ya usado
        self.refreshes = 0
        self.revoked: list[str] = []
        self.authorize_queries: list[dict] = []
        self.responses: list[dict] = []  # cuerpos recibidos en /v1/responses
        self.replies: list[dict] = []  # {'events': [...]} o {'status': 4xx, 'error': {...}}
        fake = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, *args: object) -> None:
                pass

            def _json(self, status: int, body: dict) -> None:
                data = json.dumps(body).encode()
                self.send_response(status)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Content-Length', str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def do_GET(self) -> None:
                parsed = urllib.parse.urlsplit(self.path)
                if parsed.path == '/.well-known/openid-configuration':
                    self._json(200, {
                        'issuer': fake.url, 'authorization_endpoint': f'{fake.url}/oauth/authorize',
                        'token_endpoint': f'{fake.url}/oauth/token', 'jwks_uri': f'{fake.url}/jwks',
                        'revocation_endpoint': f'{fake.url}/oauth/revoke',
                    })  # fmt: skip
                elif parsed.path == '/jwks':
                    numbers = fake.key.public_key().public_numbers()
                    self._json(200, {'keys': [{'kty': 'RSA', 'kid': 'k1', 'alg': 'RS256', 'n': _int(numbers.n),
                                               'e': _int(numbers.e)}]})  # fmt: skip
                elif parsed.path == '/v1/models':
                    self._json(200, {'models': [{'slug': 'gpt-test', 'visibility': 'list'},
                                                {'slug': 'oculto', 'visibility': 'hide'}]})  # fmt: skip
                elif parsed.path == '/oauth/authorize':
                    self._authorize(dict(urllib.parse.parse_qsl(parsed.query)))
                else:
                    self._json(404, {})

            def _responses(self, sent: dict) -> None:
                fake.responses.append({'body': sent, 'authorization': self.headers.get('Authorization')})
                reply = fake.replies.pop(0) if fake.replies else {'events': fake.text_events('{"ok": true}')}
                if 'status' in reply:
                    self._json(reply['status'], {'error': reply['error']})
                    return
                data = ''.join(f'event: {e["type"]}\ndata: {json.dumps(e)}\n\n' for e in reply['events']).encode()
                self.send_response(200)
                self.send_header('Content-Type', 'text/event-stream')
                self.send_header('Content-Length', str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def _authorize(self, query: dict) -> None:
                fake.authorize_queries.append(query)
                target = query['redirect_uri']
                if fake.options.get('deny'):
                    answer = {'error': 'access_denied', 'state': query['state']}
                else:
                    code = secrets.token_urlsafe(16)
                    fake.codes[code] = query
                    answer = {'code': code, 'state': fake.options.get('state', query['state']), 'client_id': CLIENT}
                self.send_response(302)
                self.send_header('Location', f'{target}?{urllib.parse.urlencode(answer)}')
                self.send_header('Content-Length', '0')
                self.end_headers()

            def do_POST(self) -> None:
                length = int(self.headers.get('Content-Length', 0))
                raw = self.rfile.read(length).decode()
                if self.path == '/v1/responses':
                    self._responses(json.loads(raw))
                    return
                form = dict(urllib.parse.parse_qsl(raw))
                if self.path == '/oauth/revoke':
                    fake.revoked.append(form.get('token', ''))
                    self._json(200, {})
                elif form.get('grant_type') == 'authorization_code':
                    self._json(*fake.exchange(form))
                elif form.get('grant_type') == 'refresh_token':
                    self._json(*fake.refresh(form))
                else:
                    self._json(400, {'error': 'unsupported_grant_type'})

        self.server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        self.url = f'http://127.0.0.1:{self.server.server_address[1]}'
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    @staticmethod
    def text_events(text: str) -> list[dict]:
        """Los eventos SSE de una respuesta que trae `text` en dos deltas."""
        half = len(text) // 2
        return [
            {'type': 'response.created'},
            {'type': 'response.output_text.delta', 'delta': text[:half]},
            {'type': 'response.output_text.delta', 'delta': text[half:]},
            {'type': 'response.completed', 'response': {'usage': {'input_tokens': 3, 'output_tokens': 2}}},
        ]

    def close(self) -> None:
        """Apaga el servidor."""
        self.server.shutdown()
        self.server.server_close()

    def id_token(self, nonce: str) -> str:
        """Un ID token RS256 con el plan; `bad_signature` firma con otra clave y `nonce` lo cambia."""
        claims = {
            'iss': self.url, 'aud': CLIENT, 'sub': 'user-1', 'email': 'persona@example.com',
            'exp': time.time() + 3600, 'nonce': self.options.get('nonce', nonce),
            'https://api.openai.com/auth': {'chatgpt_plan_type': 'plus'},
        }  # fmt: skip
        head = _b64(json.dumps({'alg': 'RS256', 'kid': 'k1'}).encode())
        body = _b64(json.dumps(claims).encode())
        signer = self.other if self.options.get('bad_signature') else self.key
        signature = signer.sign(f'{head}.{body}'.encode(), padding.PKCS1v15(), hashes.SHA256())
        return f'{head}.{body}.{_b64(signature)}'

    def _pair(self, scope: str, nonce: str = '') -> dict:
        refresh = secrets.token_urlsafe(24)
        self.refresh_tokens[refresh] = False
        pair = {'access_token': secrets.token_urlsafe(24), 'refresh_token': refresh, 'token_type': 'Bearer',
                'expires_in': self.options.get('expires_in', 3600), 'scope': scope}  # fmt: skip
        if nonce:
            pair['id_token'] = self.id_token(nonce)
        return pair

    def exchange(self, form: dict) -> tuple[int, dict]:
        """Canje del code con PKCE y el client_id emitido."""
        asked = self.codes.pop(form.get('code', ''), None)
        verifier = form.get('code_verifier', '')
        challenge = _b64(hashlib.sha256(verifier.encode()).digest())
        if not asked or challenge != asked['code_challenge'] or form.get('redirect_uri') != asked['redirect_uri']:
            return 400, {'error': 'invalid_grant'}
        if form.get('client_id') != CLIENT:
            return 400, {'error': 'invalid_client'}
        return 200, self._pair(self.options.get('scope', SCOPE), asked['nonce'])

    def refresh(self, form: dict) -> tuple[int, dict]:
        """Rota el refresh; uno ya usado da `refresh_token_reused`."""
        token = form.get('refresh_token', '')
        if token not in self.refresh_tokens:
            return 400, {'error': 'invalid_grant'}
        if self.refresh_tokens[token]:
            return 400, {'error': 'refresh_token_reused'}
        self.refresh_tokens[token] = True
        self.refreshes += 1
        time.sleep(self.options.get('refresh_delay', 0))
        return 200, self._pair(SCOPE)
