"""Sign in with ChatGPT con uso del plan para apps open source y locales (investigación §2.1).

Escenarios sin login: descubrimiento OIDC, la URL de autorización y la API sin token. El login es interactivo:
`uv run python docs/research/suscripciones-ia/poc/siwc_login.py` abre el navegador, recibe el callback en
`127.0.0.1:1455`, canjea con PKCE y guarda los tokens cifrados con DPAPI en `tmp/suscripciones-poc/siwc.bin`.
Con eso, los escenarios de inferencia, salida estructurada y refresh corren de verdad.
"""

from __future__ import annotations

import json
import secrets
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

from common import OUT, STRICT_SCHEMA, SYSTEM, grade, parse_json, task_prompt

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'oauth-redes-sociales/poc'))
import pkce  # noqa: E402
import token_store  # noqa: E402

ISSUER = 'https://auth.openai.com'
AUTHORIZE = f'{ISSUER}/api/accounts/authorize'
TOKEN = f'{ISSUER}/api/accounts/oauth/token'
API = 'https://api.openai.com/v1'
SCOPE = 'openid profile email offline_access resource.invoke chatgpt.tokens.use.direct'
REDIRECT = 'http://127.0.0.1:1455/auth/callback'
STORE = OUT / 'siwc.bin'
HOST_ID = OUT / 'siwc-host-id.txt'


def host_id() -> str:
    """`ext_agent_host_id`: opaco, estable por equipo y elegido antes del primer login (un urn:uuid persistido)."""
    if not HOST_ID.exists():
        HOST_ID.parent.mkdir(parents=True, exist_ok=True)
        HOST_ID.write_text(f'urn:uuid:{uuid.uuid4()}', encoding='utf-8')
    return HOST_ID.read_text(encoding='utf-8').strip()


def authorize_url(verifier: str, state: str, nonce: str, client_id: str = 'dynamic_agent_client') -> str:
    """La URL del primer registro; en una reautorización va el client_id emitido y sin agent_name_hint."""
    query = {
        'client_id': client_id,
        'response_type': 'code',
        'redirect_uri': REDIRECT,
        'scope': SCOPE,
        'resource': API,
        'state': state,
        'nonce': nonce,
        'code_challenge': pkce.challenge(verifier),
        'code_challenge_method': 'S256',
        'ext_agent_host_id': host_id(),
    }
    if client_id == 'dynamic_agent_client':
        query['agent_name_hint'] = 'Content Studio'
    return f'{AUTHORIZE}?{urllib.parse.urlencode(query)}'


def http(url: str, data: dict | None = None, token: str | None = None, body: dict | None = None) -> tuple[int, str]:
    """GET, POST de formulario o POST JSON; devuelve el estado y el cuerpo, también en un error HTTP."""
    headers = {'Authorization': f'Bearer {token}'} if token else {}
    payload = None
    if data is not None:
        payload, headers['Content-Type'] = urllib.parse.urlencode(data).encode(), 'application/x-www-form-urlencoded'
    if body is not None:
        payload, headers['Content-Type'] = json.dumps(body).encode(), 'application/json'
    request = urllib.request.Request(url, data=payload, headers={**headers, 'User-Agent': 'content-studio-poc'})
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            return response.status, response.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode('utf-8', 'replace')


def save(tokens: dict) -> None:
    """Guarda los tokens cifrados con DPAPI (solo este usuario de Windows los descifra)."""
    STORE.write_bytes(token_store.protect(json.dumps(tokens).encode()))


def _load() -> dict | None:
    return json.loads(token_store.unprotect(STORE.read_bytes())) if STORE.exists() else None


def discovery() -> dict:
    """El documento OIDC publica los endpoints de autorización, token y revocación."""
    status, text = http(f'{ISSUER}/.well-known/openid-configuration')
    doc = json.loads(text) if status == 200 else {}
    scopes = doc.get('scopes_supported') or []
    return {
        'ok': status == 200,
        'status': status,
        'authorization_endpoint': doc.get('authorization_endpoint'),
        'token_endpoint': doc.get('token_endpoint'),
        'revocation': bool(doc.get('revocation_endpoint')),
        'pkce': doc.get('code_challenge_methods_supported'),
        'scope_direct_listed': 'chatgpt.tokens.use.direct' in scopes,
    }


def authorize_reachable() -> dict:
    """La URL con dynamic_agent_client redirige al login (302); un `state` corto da 400 invalid_authorize_request."""
    url = authorize_url(pkce.new_verifier(), secrets.token_urlsafe(24), secrets.token_urlsafe(24))
    opener = urllib.request.build_opener(
        type('NoRedirect', (urllib.request.HTTPRedirectHandler,), {'redirect_request': lambda *args: None})
    )
    try:
        response = opener.open(urllib.request.Request(url, headers={'User-Agent': 'content-studio-poc'}), timeout=30)
        status, location = response.status, ''
    except urllib.error.HTTPError as error:
        status, location = error.code, error.headers.get('Location', '')
    target = urllib.parse.urlsplit(location)
    error = dict(urllib.parse.parse_qsl(target.query)).get('error')
    return {
        'ok': status < 400 and not error,
        'status': status,
        'redirects_to': f'{target.netloc}{target.path}'[:80],
        'error': error,
    }


def short_state_rejected() -> dict:
    """Con `state=probe` (5 caracteres) el servidor responde 400 sin decir qué parámetro falla."""
    url = authorize_url(pkce.new_verifier(), 'probe', 'probe')
    try:
        status = urllib.request.urlopen(
            urllib.request.Request(url, headers={'User-Agent': 'content-studio-poc'}), timeout=30
        ).status
    except urllib.error.HTTPError as error:
        status = error.code
    return {'ok': status == 400, 'status': status}


def api_without_token() -> dict:
    """Sin token, /v1/models responde 401: la API es la pública, no backend-api de ChatGPT."""
    status, _ = http(f'{API}/models')
    return {'ok': status == 401, 'status': status}


def _token() -> str | None:
    tokens = _load()
    return tokens and tokens['access_token']


def _skip() -> dict:
    return {'ok': True, 'skipped': 'needs: siwc_login.py'}


def models_with_token() -> dict:
    """/v1/models con el token del plan: los slugs con visibility == list."""
    token = _token()
    if not token:
        return _skip()
    status, text = http(f'{API}/models', token=token)
    data = json.loads(text) if status == 200 else {}
    items = data.get('models') or data.get('data') or []
    slugs = [m.get('slug') or m.get('id') for m in items if m.get('visibility', 'list') == 'list']
    return {
        'ok': status == 200 and bool(slugs),
        'status': status,
        'models': slugs[:10],
        'body': '' if status == 200 else text[:200],
    }


def _responses(extra: dict) -> dict:
    token = _token()
    if not token:
        return _skip()
    model = (models_with_token().get('models') or ['gpt-6.1-sol'])[0]
    body = {
        'model': model,
        'instructions': SYSTEM,
        'store': False,
        'stream': True,
        'input': [{'role': 'user', 'content': [{'type': 'input_text', 'text': task_prompt()}]}],
        **extra,
    }
    start = time.perf_counter()
    status, text = http(f'{API}/responses', token=token, body=body)
    events = [
        json.loads(line[5:])
        for line in text.splitlines()
        if line.startswith('data:') and line[5:].strip().startswith('{')
    ]
    done = next((e for e in events if e.get('type') == 'response.completed'), None)
    failed = next((e for e in events if e.get('type') in ('response.failed', 'error')), None)
    output = ''.join(e.get('delta', '') for e in events if e.get('type') == 'response.output_text.delta')
    usage = (done or {}).get('response', {}).get('usage') or {}
    return {
        'ok': done is not None,
        'status': status,
        'model': model,
        'secs': round(time.perf_counter() - start, 1),
        'tokens_in': usage.get('input_tokens'),
        'tokens_out': usage.get('output_tokens'),
        'error': (failed or {}) and json.dumps(failed)[:300] or (text[:300] if status != 200 else ''),
        **grade(parse_json(output)),
    }


def responses_plain() -> dict:
    """POST /v1/responses con store false y stream true: el JSON llega por response.output_text.delta."""
    return _responses({})


def responses_json_schema() -> dict:
    """text.format json_schema (Structured Outputs): ¿lo admite la preview con el plan?"""
    fmt = {'type': 'json_schema', 'name': 'cues', 'schema': STRICT_SCHEMA, 'strict': True}
    return _responses({'text': {'format': fmt}})


def refresh_rotates() -> dict:
    """El refresh devuelve un refresh_token nuevo: hay que guardarlo antes de usar el access."""
    tokens = _load()
    if not tokens:
        return _skip()
    status, text = http(
        TOKEN,
        data={
            'grant_type': 'refresh_token',
            'client_id': tokens['client_id'],
            'refresh_token': tokens['refresh_token'],
            'resource': API,
        },
    )
    if status != 200:
        return {'ok': False, 'status': status, 'body': text[:200]}
    fresh = json.loads(text)
    save({**tokens, **fresh, 'obtained_at': time.time()})
    return {
        'ok': True,
        'rotated': fresh.get('refresh_token') != tokens['refresh_token'],
        'expires_in': fresh.get('expires_in'),
    }


SCENARIOS = [
    discovery,
    authorize_reachable,
    short_state_rejected,
    api_without_token,
    models_with_token,
    responses_plain,
    responses_json_schema,
    refresh_rotates,
]
