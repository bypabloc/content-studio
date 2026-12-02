"""Diagnosticar un trabajo fallido (spec 055, D-2): el error y el final de su log, y el modelo explica qué pasó.

`prepare` deja en los params el tipo, los params, el error y las últimas 200 líneas del log (8000 caracteres como
máximo), así el diagnóstico queda en `params.json`. `context` lo reutiliza el chat (spec 057).
"""

from __future__ import annotations

import json
import sqlite3
from collections.abc import Callable

from content_studio import paths
from content_studio.db import jobs
from content_studio.llm import prompts

LOG_DIR = paths.LOGS / 'jobs'
LOG_LINES = 200
MAX_LOG = 8000
MAX_VALUE = 300
SCHEMA = {
    'type': 'object',
    'properties': {
        'cause': {'type': 'string', 'minLength': 1, 'maxLength': 600},
        'steps': {
            'type': 'array',
            'minItems': 1,
            'maxItems': 5,
            'items': {'type': 'string', 'minLength': 1, 'maxLength': 300},
        },
        'retry': {'type': 'boolean'},
    },
    'required': ['cause', 'steps', 'retry'],
}
Ask = Callable[..., dict]


def _short(value: object) -> object:
    """Un valor de los params sin textos largos (un guion entero no ayuda a diagnosticar)."""
    if isinstance(value, str) and len(value) > MAX_VALUE:
        return value[:MAX_VALUE] + '…'
    if isinstance(value, list):
        return [_short(item) for item in value[:20]]
    if isinstance(value, dict):
        return {key: _short(item) for key, item in value.items()}
    return value


def _tail(job_id: int) -> str:
    path = LOG_DIR / f'{job_id}.log'
    if not path.is_file():
        return ''
    lines = path.read_text(encoding='utf-8', errors='replace').splitlines()[-LOG_LINES:]
    return '\n'.join(lines)[-MAX_LOG:]


def context(conn: sqlite3.Connection, job_id: int) -> dict | None:
    """Lo que hace falta para entender un trabajo: tipo, estado, params, error y final del log; None si no existe."""
    job = jobs.get(conn, job_id)
    if job is None:
        return None
    return {
        'id': job['id'],
        'kind': job['kind'],
        'status': job['status'],
        'params': _short(job.get('params') or {}),
        'error_code': job.get('error_code'),
        'error_detail': job.get('error_detail'),
        'log': _tail(job_id),
    }


def prepare(conn: sqlite3.Connection, params: dict) -> tuple[dict, None]:
    """Agrega el contexto del trabajo a diagnosticar."""
    job_id = params.get('job_id')
    found = context(conn, job_id) if isinstance(job_id, int) else None
    return {**params, 'job': found}, None


def validate(params: dict) -> list[dict]:
    """El trabajo existe y terminó con error."""
    job = params.get('job')
    if not job:
        return [{'code': 'job_not_found', 'params': {'job_id': params.get('job_id')}}]
    if job['status'] != 'error':
        return [{'code': 'job_not_failed', 'params': {'job_id': job['id']}}]
    return []


def run(params: dict, ask: Ask) -> dict:
    """Causa, pasos y si reintentar sirve, con el id del trabajo diagnosticado."""
    job = params['job']
    message = prompts.render(
        'job_diagnose',
        kind=job['kind'],
        params=json.dumps(job['params'], ensure_ascii=False),
        code=job['error_code'] or '-',
        detail=job['error_detail'] or '-',
        log=job['log'] or '(sin log)',
    )
    answer = ask([{'role': 'user', 'content': message}], SCHEMA)
    return {**answer, 'job_id': job['id']}
