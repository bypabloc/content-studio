"""ChatGPT por `codex exec`, spec 042 AC-4: el .exe nativo, login primero, schema estricto y errores."""

import json

import pytest

from content_studio.llm.client import LlmError
from content_studio.llm.providers import codex
from content_studio.llm.providers.codex import CodexProvider

SCHEMA = {
    'type': 'object',
    'properties': {'cues': {'type': 'array', 'items': {'type': 'object', 'properties': {'id': {'type': 'integer'}}}}},
    'required': ['cues'],
}
MESSAGES = [{'role': 'system', 'content': 'Solo JSON.'}, {'role': 'user', 'content': 'corrige & arregla'}]
LOGGED = {'stdout': 'Logged in using ChatGPT'}


def _events(*items):
    return '\n'.join(json.dumps(item) for item in items)


def test_ac4_prefers_native_exe(tmp_path, monkeypatch):
    """Con el .exe de @openai/codex instalado por npm, se usa ese y no el .cmd."""
    exe = tmp_path / 'npm/node_modules/@openai/codex/vendor/x86_64-pc-windows-msvc/codex/codex.exe'
    exe.parent.mkdir(parents=True)
    exe.write_bytes(b'')
    monkeypatch.setattr(codex.cli, 'which', lambda name: str(tmp_path / 'codex.CMD'))

    assert codex.native_exe(str(tmp_path)) == str(exe)
    assert codex.native_exe(str(tmp_path / 'nothing')) == str(tmp_path / 'codex.CMD')


def test_ac4_checks_login_first(fake_cli):
    """Sin sesión, llm_not_logged_in sin lanzar exec (que reintentaría 20 s)."""
    fake_cli.replies({'login': {'stdout': 'Not logged in', 'exit': 1}})

    with pytest.raises(LlmError) as error:
        CodexProvider(fake_cli.cmd).send(MESSAGES, SCHEMA, None)

    assert error.value.code == 'llm_not_logged_in'
    assert [seen['argv'][0] for seen in fake_cli.seen()] == ['login']


def test_ac4_exec_command_and_schema(fake_cli):
    """exec aislado, con el schema estricto en un archivo y el prompt (con el system) por stdin."""
    answer = {'type': 'item.completed', 'item': {'type': 'agent_message', 'text': '{"cues": []}'}}
    fake_cli.replies({'login': LOGGED, 'exec': {'stdout': _events(answer, {'type': 'turn.completed'})}})

    assert CodexProvider(fake_cli.cmd).send(MESSAGES, SCHEMA, 'gpt-x') == '{"cues": []}'

    run = fake_cli.seen()[1]
    argv = run['argv']
    assert argv[:7] == [
        'exec',
        '--json',
        '--ephemeral',
        '--skip-git-repo-check',
        '--sandbox',
        'read-only',
        '--ignore-user-config',
    ]
    assert argv[-1] == '-' and argv[argv.index('-m') + 1] == 'gpt-x'
    strict = run['schemas'][0]
    assert strict['additionalProperties'] is False
    assert strict['properties']['cues']['items']['additionalProperties'] is False
    assert run['stdin'].startswith('Solo JSON.') and run['stdin'].endswith('corrige & arregla')


def test_ac4_last_agent_message(fake_cli):
    """Con varios mensajes del agente, vale el último."""
    first = {'type': 'item.completed', 'item': {'type': 'agent_message', 'text': 'pensando'}}
    last = {'type': 'item.completed', 'item': {'type': 'agent_message', 'text': '{"cues": [{"id": 1}]}'}}
    fake_cli.replies({'login': LOGGED, 'exec': {'stdout': _events(first, last)}})

    assert CodexProvider(fake_cli.cmd).send(MESSAGES, SCHEMA, None) == '{"cues": [{"id": 1}]}'


@pytest.mark.parametrize(
    ('message', 'code'),
    [('You hit your usage limit. Upgrade or try later.', 'llm_quota_exceeded'), ('boom', 'llm_provider_failed')],
)
def test_ac4_turn_failed(fake_cli, message, code):
    """turn.failed por cuota es llm_quota_exceeded; cualquier otro, llm_provider_failed."""
    failed = {'type': 'turn.failed', 'error': {'message': message}}
    fake_cli.replies({'login': LOGGED, 'exec': {'stdout': _events(failed), 'exit': 1}})

    with pytest.raises(LlmError) as error:
        CodexProvider(fake_cli.cmd).send(MESSAGES, SCHEMA, None)

    assert error.value.code == code


def test_ac4_status_reads_plan_and_models(fake_cli, monkeypatch):
    """Con sesión, app-server da el plan y los modelos; el correo de la cuenta no sale."""
    fake_cli.replies({'login': LOGGED})
    account = {'account': {'type': 'chatgpt', 'planType': 'plus', 'email': 'someone@example.com'}}
    rpc = {'account/read': account, 'model/list': {'data': [{'id': 'gpt-a'}, {'id': 'gpt-b'}]}}
    monkeypatch.setenv('FAKE_CLI_RPC', json.dumps(rpc))

    status = CodexProvider(fake_cli.cmd).describe()

    assert status == {
        'id': 'codex',
        'personal_use_only': True,
        'experimental': False,
        'installed': True,
        'logged_in': True,
        'plan': 'plus',
        'models': ['gpt-a', 'gpt-b'],
        'quota': None,
    }


def test_ac1_status_reads_the_quota(fake_cli, monkeypatch):
    """Spec 058, AC-1: account/rateLimits/read da la ventana de 5 horas y la semanal con su porcentaje usado."""
    fake_cli.replies({'login': LOGGED})
    limits = {
        'rateLimits': {
            'primary': {'usedPercent': 42, 'windowDurationMins': 300, 'resetsAt': 1796230800},
            'secondary': {'usedPercent': 7, 'windowDurationMins': 10080},
        }
    }
    rpc = {
        'account/read': {'account': {'planType': 'plus'}},
        'model/list': {'data': []},
        'account/rateLimits/read': limits,
    }
    monkeypatch.setenv('FAKE_CLI_RPC', json.dumps(rpc))

    found = CodexProvider(fake_cli.cmd).describe()['quota']

    assert found['windows'] == [
        {'window': 'five_hour', 'used_percent': 42.0, 'resets_at': '2026-12-02T17:00:00+00:00', 'status': None},
        {'window': 'seven_day', 'used_percent': 7.0, 'resets_at': None, 'status': None},
    ]
    assert found['updated_at']
