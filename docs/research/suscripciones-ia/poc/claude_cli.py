"""Claude Pro/Max por el binario oficial `claude` sin modificar (investigación §3.2).

La app nunca toca el token: el usuario inicia sesión en Claude Code y la app solo lanza `claude -p`.
"""

from __future__ import annotations

import concurrent.futures
import json
import shutil
import tempfile

from common import SCHEMA, SYSTEM, clean_env, grade, parse_json, run, task_prompt

EXE = shutil.which('claude')
# Aislado: sin herramientas, sin MCP del usuario, sin settings (hooks y plugins) ni sesión guardada
ISOLATED = ['--tools', '', '--strict-mcp-config', '--setting-sources', '', '--no-session-persistence']
ISOLATED += ['--disable-slash-commands']


def _ask(*flags: str, prompt: str | None = None, env: dict | None = None) -> dict:
    result = run([EXE, '-p', '--output-format', 'json', *flags], stdin=prompt or task_prompt(), env=env)
    try:
        body = json.loads(result['out'])
    except json.JSONDecodeError:
        return {**result, 'body': None}
    return {**result, 'body': body}


def _summary(result: dict) -> dict:
    body = result.get('body') or {}
    usage = body.get('usage') or {}
    answer = body.get('structured_output') or parse_json(body.get('result', ''))
    tokens_in = usage.get('input_tokens', 0) + usage.get('cache_read_input_tokens', 0)
    tokens_in += usage.get('cache_creation_input_tokens', 0)
    return {
        'secs': result['secs'],
        'code': result['code'],
        'is_error': body.get('is_error'),
        'tokens_in': tokens_in,
        'tokens_out': usage.get('output_tokens'),
        'equivalent_usd': body.get('total_cost_usd'),
        'model': next(iter(body.get('modelUsage') or {}), None),
        **grade(answer),
    }


def auth_status() -> dict:
    """`claude auth status` dice si hay sesión y de qué tipo, sin exponer el token (no se guarda el correo)."""
    result = run([EXE, 'auth', 'status'])
    body = json.loads(result['out'])
    keep = {k: body.get(k) for k in ('loggedIn', 'authMethod', 'subscriptionType', 'planTier')}
    return {'ok': body.get('loggedIn') is True, 'secs': result['secs'], **keep}


def print_json_isolated() -> dict:
    """-p aislado con system prompt propio: la respuesta llega en `result` y hay que extraer el JSON."""
    found = _summary(_ask(*ISOLATED, '--system-prompt', SYSTEM))
    return {'ok': found['valid'], **found}


def print_json_default() -> dict:
    """-p sin aislar: carga el system prompt de Claude Code, las herramientas y los hooks del usuario."""
    found = _summary(_ask())
    return {'ok': found['code'] == 0, **found}


def json_schema() -> dict:
    """--json-schema: la salida estructurada llega validada en `structured_output`."""
    found = _summary(_ask(*ISOLATED, '--system-prompt', SYSTEM, '--json-schema', json.dumps(SCHEMA)))
    return {'ok': found['valid'], **found}


def model_haiku() -> dict:
    """--model haiku: el más barato en cuota y el más rápido."""
    found = _summary(
        _ask(*ISOLATED, '--system-prompt', SYSTEM, '--json-schema', json.dumps(SCHEMA), '--model', 'haiku')
    )
    return {'ok': found['valid'], **found}


def stream_json() -> dict:
    """stream-json: eventos JSONL (system/init, assistant, result) para mostrar progreso."""
    flags = [*ISOLATED, '--system-prompt', SYSTEM, '--verbose', '--model', 'haiku']
    result = run([EXE, '-p', '--output-format', 'stream-json', *flags], stdin=task_prompt())
    events = [json.loads(line) for line in result['out'].splitlines() if line.strip().startswith('{')]
    kinds = sorted({event.get('type', '?') for event in events})
    final = next((event for event in reversed(events) if event.get('type') == 'result'), {})
    limit = next((event.get('rate_limit_info') for event in events if event.get('type') == 'rate_limit_event'), None)
    return {
        'ok': 'result' in kinds,
        'secs': result['secs'],
        'events': len(events),
        'types': kinds,
        'rate_limit_info': limit,
        **grade(parse_json(final.get('result', ''))),
    }


def not_logged_in() -> dict:
    """Con una carpeta de configuración vacía (otro usuario sin sesión): ¿falla rápido y con qué mensaje?"""
    with tempfile.TemporaryDirectory(prefix='cs-poc-claude-') as empty:
        result = run([EXE, '-p', *ISOLATED], stdin='hola', timeout=90, env=clean_env(CLAUDE_CONFIG_DIR=empty))
    message = (result['out'] + result['err']).strip().splitlines()[-1:] or ['']
    return {
        'ok': result['code'] not in (0, None),
        'code': result['code'],
        'secs': result['secs'],
        'message': message[0][:200],
    }


def bare_skips_oauth() -> dict:
    """--bare no lee OAuth: sin ANTHROPIC_API_KEY debe fallar. Confirma que la app no puede usar --bare."""
    env = {k: v for k, v in clean_env().items() if k != 'ANTHROPIC_API_KEY'}
    result = run([EXE, '-p', '--bare', '--tools', ''], stdin='hola', timeout=90, env=env)
    message = (result['out'] + result['err']).strip().splitlines()[-1:] or ['']
    return {'ok': result['code'] != 0, 'code': result['code'], 'secs': result['secs'], 'message': message[0][:200]}


def stdin_is_literal() -> dict:
    """El prompt por stdin no pasa por ninguna shell: &, | y %PATH% llegan tal cual."""
    tricky = 'a & b | c "d" %PATH% $(whoami)'
    body = (
        _ask(*ISOLATED, '--model', 'haiku', prompt=f'Repite exactamente este texto, sin nada más: {tricky}').get('body')
        or {}
    )
    return {'ok': tricky in body.get('result', ''), 'echo': body.get('result', '')[:120]}


def parallel_three() -> dict:
    """Tres pedidos a la vez: ¿la suscripción los atiende en paralelo o los serializa?"""
    flags = [*ISOLATED, '--system-prompt', SYSTEM, '--json-schema', json.dumps(SCHEMA), '--model', 'haiku']
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        found = [_summary(item) for item in pool.map(lambda _: _ask(*flags), range(3))]
    return {'ok': all(item['valid'] for item in found), 'each_secs': [item['secs'] for item in found]}


SCENARIOS = [
    auth_status,
    print_json_isolated,
    print_json_default,
    json_schema,
    model_haiku,
    stream_json,
    not_logged_in,
    bare_skips_oauth,
    stdin_is_literal,
    parallel_three,
]
