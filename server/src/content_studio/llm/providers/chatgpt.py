"""ChatGPT con la cuenta del usuario por Sign in with ChatGPT y la Responses API (spec 044, D-7 y D-8).

Experimental: es una preview de OpenAI para apps open source (login real probado el 2026-12-01). Cada pedido toma el
access vigente (`oauth.access_token` refresca si hace falta), manda `store: false` y `stream: true` y junta los
`response.output_text.delta`. Si la preview rechaza `text.format`, reintenta sin él: la validación de `client.ask`
sigue igual.
"""

from __future__ import annotations

import json
import sqlite3
import time
import urllib.error
import urllib.request
from pathlib import Path

from content_studio import paths
from content_studio.common import dpapi
from content_studio.db import connection
from content_studio.llm import quota, schema
from content_studio.llm.chatgpt import oauth, store
from content_studio.llm.client import LlmError
from content_studio.llm.providers.base import DEFAULT_SYSTEM, Provider

API = oauth.RESOURCE
TIMEOUT = 300.0
MODELS_SECONDS = 600.0
UNSUPPORTED = 'subscription_sharing_unsupported_capability'
_models: dict[str, tuple[float, list[str]]] = {}


def body(messages: list[dict], rule: dict, model: str, with_format: bool = True) -> dict:
    """El cuerpo de `POST /v1/responses`: los `system` van en `instructions` y el resto en `input`."""
    system = '\n\n'.join(m['content'] for m in messages if m['role'] == 'system') or DEFAULT_SYSTEM
    turns = [
        {'role': m['role'], 'content': [{'type': 'output_text' if m['role'] == 'assistant' else 'input_text',
                                         'text': m['content']}]}
        for m in messages
        if m['role'] != 'system'
    ]  # fmt: skip
    found = {'model': model, 'instructions': system, 'input': turns, 'store': False, 'stream': True}
    if with_format:
        found['text'] = {
            'format': {'type': 'json_schema', 'name': 'result', 'schema': schema.strict(rule), 'strict': True}
        }
    return found


def _error(status: int, payload: dict) -> LlmError:
    """El código de la API según el error de OpenAI (`errors-and-recovery` de la preview)."""
    error = payload.get('error') if isinstance(payload.get('error'), dict) else payload
    code = str((error or {}).get('code') or (error or {}).get('type') or '')
    if code in ('usage_limit_exceeded', 'subscription_sharing_usage_limit_exceeded') or status == 429:
        quota.remember('chatgpt', [quota.window('five_hour', 100, None, 'exhausted')])  # spec 058, D-3
        return LlmError('llm_quota_exceeded')
    if code == 'user_not_eligible':
        return LlmError('llm_not_eligible')
    if status == 401 or code in ('invalid_token', 'token_expired'):
        return LlmError('llm_not_logged_in')
    return LlmError('llm_provider_failed', [f'{status} {code}'.strip()])


def _request(url: str, token: str, payload: dict | None = None) -> urllib.request.Request:
    headers = {'Authorization': f'Bearer {token}', 'User-Agent': 'content-studio'}
    data = None
    if payload is not None:
        data, headers['Content-Type'] = json.dumps(payload).encode(), 'application/json'
    return urllib.request.Request(url, data=data, headers=headers)


def stream(token: str, payload: dict) -> str:
    """El texto de la respuesta en SSE; un error HTTP sube como `(status, cuerpo)` en `urllib.error.HTTPError`."""
    parts: list[str] = []
    with urllib.request.urlopen(_request(f'{API}/responses', token, payload), timeout=TIMEOUT) as response:
        for raw in response:
            line = raw.decode('utf-8', 'replace').strip()
            if not line.startswith('data:') or not line[5:].strip().startswith('{'):
                continue
            event = json.loads(line[5:])
            kind = event.get('type')
            if kind == 'response.output_text.delta':
                parts.append(event.get('delta', ''))
            elif kind == 'response.completed':
                quota.remember('chatgpt', [])  # respondió: la cuota ya no está agotada
                return ''.join(parts)
            elif kind in ('response.failed', 'error'):
                failure = (event.get('response') or {}).get('error') or event.get('error') or event
                raise _error(200, {'error': failure})
    raise LlmError('llm_provider_failed', ['stream ended without response.completed'])


def _read(error: urllib.error.HTTPError) -> dict:
    try:
        found = json.loads(error.read() or b'{}')
    except ValueError:
        return {}
    return found if isinstance(found, dict) else {}


def models(token: str) -> list[str]:
    """Los slugs de `GET /v1/models` con `visibility == list`, con caché de 10 min."""
    cached = _models.get(token[-16:])
    if cached and time.monotonic() - cached[0] < MODELS_SECONDS:
        return cached[1]
    with urllib.request.urlopen(_request(f'{API}/models', token), timeout=30) as response:
        data = json.loads(response.read())
    items = data.get('models') or data.get('data') or []
    found = [m.get('slug') or m.get('id') for m in items if m.get('visibility', 'list') == 'list']
    _models[token[-16:]] = (time.monotonic(), [slug for slug in found if slug])
    return _models[token[-16:]][1]


class ChatgptProvider(Provider):
    """La cuenta de ChatGPT de Ajustes; `conn` para el estado de la API, o la base de `paths.db_path()`."""

    id = 'chatgpt'
    experimental = True

    def __init__(self, conn: sqlite3.Connection | None = None, db: Path | None = None) -> None:
        """Sin `conn`, abre la base del trabajo (el runner la pasa en `CONTENT_STUDIO_DB`)."""
        self.conn = conn
        self.db = db

    def _conn(self) -> sqlite3.Connection:
        return self.conn or connection.connect(self.db or paths.db_path())

    def send(self, messages: list[dict], rule: dict, model: str | None) -> str:
        """El JSON de la respuesta; sin formato si la preview no lo admite."""
        if not dpapi.available():
            raise LlmError('llm_not_logged_in')
        token = oauth.access_token(self._conn())
        try:
            chosen = model or next(iter(models(token)), None)
        except (urllib.error.URLError, ValueError) as error:
            raise LlmError('llm_provider_failed', [str(error)]) from error
        if not chosen:
            raise LlmError('llm_provider_failed', ['no models'])
        try:
            return stream(token, body(messages, rule, chosen))
        except urllib.error.HTTPError as error:
            payload = _read(error)
            found = payload.get('error')
            failure: dict = found if isinstance(found, dict) else {}
            if failure.get('code') != UNSUPPORTED or not str(failure.get('param', '')).startswith('text'):
                raise _error(error.code, payload) from error
        try:
            return stream(token, body(messages, rule, chosen, with_format=False))
        except urllib.error.HTTPError as error:
            raise _error(error.code, _read(error)) from error

    def status(self) -> dict:
        """Del registro, sin red: sesión, plan, si aprobó usar el plan y el estado del login."""
        record = (store.load(self._conn()) if dpapi.available() else None) or {}
        signed_in = record.get('state') == 'signed_in' and bool(record.get('access_token'))
        return {
            'installed': dpapi.available(),
            'logged_in': signed_in,
            'plan': record.get('plan') if signed_in else None,
            'models': [],
            'state': record.get('state') or 'signed_out',
            'plan_usage': bool(record.get('plan_usage')) and signed_in,
        }
