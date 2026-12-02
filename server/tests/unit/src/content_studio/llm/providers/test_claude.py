"""Claude por `claude -p`, spec 042 AC-3: comando aislado, salida estructurada y errores."""

import json

import pytest

from content_studio.llm.client import LlmError
from content_studio.llm.providers.claude import ClaudeProvider

SCHEMA = {
    'type': 'object',
    'properties': {'cues': {'type': 'array', 'items': {'type': 'object', 'properties': {'id': {'type': 'integer'}}}}},
    'required': ['cues'],
}
MESSAGES = [{'role': 'system', 'content': 'Solo JSON.'}, {'role': 'user', 'content': 'corrige & arregla'}]


def test_ac3_isolated_command(fake_cli):
    """Lleva las banderas de aislamiento, el system propio y el schema; el prompt va por stdin; nunca --bare."""
    fake_cli.reply(json.dumps({'type': 'result', 'is_error': False, 'structured_output': {'cues': []}}))

    ClaudeProvider(fake_cli.cmd).send(MESSAGES, SCHEMA, 'haiku')

    seen = fake_cli.seen()[0]
    argv = seen['argv']
    assert argv[:4] == ['-p', '--output-format', 'stream-json', '--verbose']
    for flag in ['--tools', '--strict-mcp-config', '--setting-sources', '--no-session-persistence']:
        assert flag in argv
    assert argv[argv.index('--system-prompt') + 1] == 'Solo JSON.'
    assert json.loads(argv[argv.index('--json-schema') + 1]) == SCHEMA
    assert argv[argv.index('--model') + 1] == 'haiku'
    assert '--bare' not in argv
    assert seen['stdin'] == 'corrige & arregla'


def test_ac3_without_model_uses_the_cli_default(fake_cli):
    """Sin modelo elegido no se pasa --model."""
    fake_cli.reply(json.dumps({'is_error': False, 'result': '{"cues": []}'}))

    ClaudeProvider(fake_cli.cmd).send(MESSAGES, SCHEMA, None)

    assert '--model' not in fake_cli.seen()[0]['argv']


def test_ac3_reads_structured_output(fake_cli):
    """structured_output llega ya validado por el CLI."""
    fake_cli.reply(json.dumps({'is_error': False, 'result': '', 'structured_output': {'cues': [{'id': 1}]}}))

    assert json.loads(ClaudeProvider(fake_cli.cmd).send(MESSAGES, SCHEMA, None)) == {'cues': [{'id': 1}]}


def test_ac3_falls_back_to_result_text(fake_cli):
    """Sin structured_output se usa el texto de result."""
    fake_cli.reply(json.dumps({'is_error': False, 'result': '{"cues": []}'}))

    assert ClaudeProvider(fake_cli.cmd).send(MESSAGES, SCHEMA, None) == '{"cues": []}'


def test_ac3_not_logged_in(fake_cli):
    """«Not logged in» del CLI es llm_not_logged_in."""
    fake_cli.reply('Not logged in · Please run /login', exit=1)

    with pytest.raises(LlmError) as error:
        ClaudeProvider(fake_cli.cmd).send(MESSAGES, SCHEMA, None)

    assert error.value.code == 'llm_not_logged_in'


def test_ac3_quota(fake_cli):
    """Un error de límite de uso es llm_quota_exceeded."""
    fake_cli.reply(json.dumps({'is_error': True, 'result': 'Claude AI usage limit reached|1796230800'}), exit=1)

    with pytest.raises(LlmError) as error:
        ClaudeProvider(fake_cli.cmd).send(MESSAGES, SCHEMA, None)

    assert error.value.code == 'llm_quota_exceeded'


def test_ac3_status_hides_email(fake_cli):
    """El estado dice la sesión y el plan, nunca el correo."""
    fake_cli.reply(json.dumps({'loggedIn': True, 'subscriptionType': 'max', 'email': 'someone@example.com'}))

    status = ClaudeProvider(fake_cli.cmd).describe()

    assert status['logged_in'] is True and status['plan'] == 'max'
    assert 'someone@example.com' not in json.dumps(status)
    assert status['models'] == ['haiku', 'sonnet', 'opus']


def test_ac3_status_reads_pretty_json(fake_cli):
    """`claude auth status` imprime JSON en varias líneas: igual se lee la sesión (regresión de la verificación)."""
    fake_cli.reply(json.dumps({'loggedIn': True, 'subscriptionType': 'max'}, indent=2))

    status = ClaudeProvider(fake_cli.cmd).describe()

    assert status['logged_in'] is True and status['plan'] == 'max'


def test_ac2_stream_json_saves_the_quota(fake_cli, quota_calls):
    """Spec 058, AC-2: el último rate_limit_event queda como cuota y la respuesta es la línea result."""
    events = [
        {'type': 'system', 'subtype': 'init'},
        {
            'type': 'rate_limit_event',
            'rate_limit_info': {'status': 'allowed', 'resetsAt': 1796230800, 'rateLimitType': 'five_hour'},
        },
        {'type': 'assistant', 'message': {}},
        {'type': 'result', 'is_error': False, 'structured_output': {'cues': []}},
    ]
    fake_cli.reply('\n'.join(json.dumps(event) for event in events))

    answer = ClaudeProvider(fake_cli.cmd).send(MESSAGES, SCHEMA, None)

    assert json.loads(answer) == {'cues': []}
    assert quota_calls == [
        (
            'claude',
            [
                {
                    'window': 'five_hour',
                    'used_percent': None,
                    'resets_at': '2026-12-02T17:00:00+00:00',
                    'status': 'allowed',
                }
            ],
        )
    ]
