"""ChatGPT Plus/Pro por `codex exec` con la sesión de Codex del usuario (investigación §2.2, uso personal).

En Windows, npm instala `codex.cmd`: un .cmd pasa por cmd.exe y sus argumentos se pueden inyectar. La prueba busca
el `codex.exe` nativo que trae el paquete y manda el prompt por stdin.
"""

from __future__ import annotations

import json
import os
import shutil
import tempfile
from pathlib import Path

from common import OUT, SCHEMA, STRICT_SCHEMA, clean_env, grade, parse_json, run, task_prompt

CMD = shutil.which('codex')
EXEC = ['exec', '--json', '--ephemeral', '--skip-git-repo-check', '--sandbox', 'read-only', '--ignore-user-config']


def native_exe() -> str | None:
    """El codex.exe dentro de @openai/codex (npm) o el que esté en el PATH."""
    root = Path(os.environ.get('APPDATA', '')) / 'npm/node_modules/@openai/codex'
    found = sorted(root.rglob('codex.exe')) if root.exists() else []
    return str(found[0]) if found else shutil.which('codex.exe')


EXE = native_exe() or CMD


def _exec(*flags: str, env: dict | None = None) -> dict:
    result = run([EXE, *EXEC, *flags, '-'], stdin=task_prompt(), env=env)
    events = [json.loads(line) for line in result['out'].splitlines() if line.strip().startswith('{')]
    messages = [
        e['item'].get('text', '')
        for e in events
        if e.get('type') == 'item.completed' and e.get('item', {}).get('type') == 'agent_message'
    ]
    usage = next((e.get('usage') for e in events if e.get('type') == 'turn.completed'), None) or {}
    errors = [e.get('message') or e.get('error') for e in events if e.get('type') in ('error', 'turn.failed')]
    return {
        'code': result['code'],
        'secs': result['secs'],
        'types': sorted({e.get('type', '?') for e in events}),
        'tokens_in': usage.get('input_tokens'),
        'tokens_cached': usage.get('cached_input_tokens'),
        'tokens_out': usage.get('output_tokens'),
        'errors': [str(e)[:200] for e in errors],
        'stderr': result['err'][-300:] if result['code'] else '',
        **grade(parse_json(messages[-1] if messages else '')),
    }


def native_exe_found() -> dict:
    """¿Hay un codex.exe nativo? Evita lanzar el .cmd por cmd.exe."""
    exe = native_exe()
    return {'ok': exe is not None, 'exe': exe and Path(exe).name, 'cmd_shim': CMD and Path(CMD).name}


def cmd_shim_injection() -> dict:
    """Demuestra el riesgo del .cmd: un argumento con & ejecuta un segundo comando (aquí, un echo inofensivo)."""
    cmd = shutil.which('codex.cmd')
    if not cmd:
        return {'ok': True, 'skipped': 'no codex.cmd'}
    result = run([cmd, '--version', 'x&echo INJECTED-BY-ARG'], timeout=60)
    injected = 'INJECTED-BY-ARG' in result['out']
    return {'ok': True, 'injected': injected, 'note': 'injected=true: nunca pasar texto del usuario por argv a un .cmd'}


def login_status() -> dict:
    """`codex login status` dice el modo (ChatGPT o API key) sin mostrar el token."""
    result = run([EXE, 'login', 'status'], timeout=60)
    text = (result['out'] + result['err']).strip()
    return {'ok': result['code'] == 0 and 'ChatGPT' in text, 'secs': result['secs'], 'status': text[:80]}


def exec_plain() -> dict:
    """exec --json: eventos JSONL; la respuesta es el último agent_message."""
    found = _exec()
    return {'ok': found['valid'], **found}


def output_schema_task() -> dict:
    """--output-schema con el schema de la tarea tal cual: OpenAI lo rechaza (falta additionalProperties: false)."""
    path = OUT / 'codex-schema-task.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(SCHEMA), encoding='utf-8')
    found = _exec('--output-schema', str(path))
    rejected = found['code'] != 0 and any('additionalProperties' in error for error in found['errors'])
    return {'ok': rejected, 'expected': 'rejected', **found}


def output_schema_strict() -> dict:
    """--output-schema con la variante estricta: la que acepta Structured Outputs."""
    path = OUT / 'codex-schema-strict.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(STRICT_SCHEMA), encoding='utf-8')
    found = _exec('--output-schema', str(path))
    return {'ok': found['valid'], **found}


def low_effort() -> dict:
    """-c model_reasoning_effort=low: menos cuota y menos espera para una tarea de corrección."""
    path = OUT / 'codex-schema-strict.json'
    found = _exec('--output-schema', str(path), '-c', 'model_reasoning_effort="low"')
    return {'ok': found['valid'], **found}


def not_logged_in() -> dict:
    """CODEX_HOME vacío: ¿falla rápido y con qué mensaje?"""
    with tempfile.TemporaryDirectory(prefix='cs-poc-codex-', ignore_cleanup_errors=True) as empty:
        found = _exec(env=clean_env(CODEX_HOME=empty))
    return {
        'ok': found['code'] not in (0, None),
        'code': found['code'],
        'secs': found['secs'],
        'message': (found['errors'] or [found['stderr']])[0][:200],
    }


SCENARIOS = [
    native_exe_found,
    cmd_shim_injection,
    login_status,
    exec_plain,
    output_schema_task,
    output_schema_strict,
    low_effort,
    not_logged_in,
]
