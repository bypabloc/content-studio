"""Google AI Pro/Ultra (o cuenta gratis) por Antigravity CLI sin modificar, en modo headless (investigación §4.2).

`agy -p` toma como prompt el argumento que le sigue: el prompt va pegado (`-p=<texto>`). agy.exe es nativo, así que
argv no pasa por cmd.exe, pero Windows limita la línea de comandos a 32 767 caracteres; para textos largos queda
`--input-format stream-json` por stdin.
"""

from __future__ import annotations

import json
import shutil
import tempfile

from common import SCHEMA, SYSTEM, clean_env, grade, parse_json, run, task_prompt

EXE = shutil.which('agy')
FAST = 'gemini-4-neon-low'


def _ask(*flags: str, prompt: str | None = None, env: dict | None = None, timeout: float = 240) -> dict:
    text = f'{SYSTEM}\n\n{prompt or task_prompt()}'
    result = run([EXE, f'-p={text}', '--output-format', 'json', *flags], timeout=timeout, env=env)
    try:
        body = json.loads(result['out'].strip().splitlines()[-1])
    except (json.JSONDecodeError, IndexError):
        body = {}
    usage = body.get('usage') or {}
    return {
        'code': result['code'],
        'secs': result['secs'],
        'status': body.get('status'),
        'model_secs': body.get('duration_seconds') and round(body['duration_seconds'], 1),
        'tokens_in': usage.get('input_tokens'),
        'tokens_out': usage.get('output_tokens'),
        'stderr': result['err'][-200:] if result['code'] else '',
        **grade(parse_json(body.get('response', ''))),
    }


def models() -> dict:
    """`agy models`: Gemini 4 (Neon, Carbon, Hydrogen) y también Claude con la cuota de Google."""
    result = run([EXE, 'models'], timeout=60)
    ids = [line.split('\t')[0] for line in result['out'].splitlines() if '\t' in line]
    return {'ok': bool(ids), 'secs': result['secs'], 'count': len(ids), 'models': ids}


def print_json_default() -> dict:
    """-p con el modelo por defecto y la respuesta en `response`."""
    found = _ask()
    return {'ok': found['valid'], **found}


def print_json_fast() -> dict:
    """El mismo pedido con un modelo chico y effort low."""
    found = _ask('--model', FAST, '--effort', 'low')
    return {'ok': found['valid'], **found}


def json_schema() -> dict:
    """--json-schema: la salida estructurada que pide la tarea."""
    found = _ask('--model', FAST, '--json-schema', json.dumps(SCHEMA))
    return {'ok': found['valid'], **found}


def _stream(*flags: str, text: str) -> tuple[dict, list[dict]]:
    message = {'event': 'user', 'message': {'role': 'user', 'content': text}}
    cmd = [EXE, '-p=', '--input-format', 'stream-json', '--output-format', 'stream-json', '--model', FAST, *flags]
    result = run(cmd, stdin=json.dumps(message) + '\n', timeout=240)
    return result, [json.loads(line) for line in result['out'].splitlines() if line.strip().startswith('{')]


def stream_json_stdin() -> dict:
    """--input-format stream-json por stdin (`{"event": "user", "message": {...}}`): sin el límite de argv."""
    result, events = _stream(text=f'{SYSTEM}\n\n{task_prompt()}')
    final = next((e['result'] for e in reversed(events) if e.get('event') == 'result'), {})
    return {
        'ok': final.get('status') == 'SUCCESS',
        'code': result['code'],
        'secs': result['secs'],
        'events': sorted({e.get('event', '?') for e in events}),
        **grade(parse_json(final.get('response', ''))),
    }


def tools_exposed() -> dict:
    """El evento init lista las herramientas del agente (shell, navegador, archivos); ¿y con --mode plan?"""
    found = {}
    for mode in ('default', 'plan'):
        _, events = _stream(*(['--mode', 'plan'] if mode == 'plan' else []), text='Responde solo: OK')
        init = next((e.get('init', {}) for e in events if e.get('event') == 'init'), {})
        found[mode] = {
            'tools': len(init.get('tools', [])),
            'permission_mode': init.get('permission_mode'),
            'run_command': 'run_command' in init.get('tools', []),
        }
    return {'ok': True, **found}


def argv_too_long() -> dict:
    """Un prompt de 40 000 caracteres por argv: Windows lo rechaza antes de lanzar el proceso."""
    try:
        found = _ask('--model', FAST, prompt='a ' * 20_000, timeout=60)
    except OSError as error:  # WinError 206: el nombre o la extensión son demasiado largos
        return {'ok': True, 'error': str(error)[:120]}
    return {'ok': False, **found}


def profile_override_keeps_session() -> dict:
    """Con USERPROFILE, HOME y APPDATA en una carpeta vacía la sesión sigue: agy guarda la credencial fuera del perfil.

    La app no puede simular «sin sesión» cambiando el entorno; lo detecta por el error del primer pedido.
    """
    with tempfile.TemporaryDirectory(prefix='cs-poc-agy-', ignore_cleanup_errors=True) as empty:
        env = clean_env(USERPROFILE=empty, HOME=empty, APPDATA=empty, LOCALAPPDATA=empty)
        found = _ask('--print-timeout', '60s', '--model', FAST, prompt='Responde solo: OK', env=env, timeout=90)
    return {'ok': True, 'still_logged_in': found['code'] == 0, 'code': found['code'], 'secs': found['secs']}


SCENARIOS = [
    models,
    print_json_default,
    print_json_fast,
    json_schema,
    stream_json_stdin,
    tools_exposed,
    argv_too_long,
    profile_override_keeps_session,
]
