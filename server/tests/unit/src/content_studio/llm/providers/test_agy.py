"""Antigravity por `agy -p`, spec 042 AC-5: stdin stream-json, el evento result y errores."""

import json

import pytest

from content_studio.llm.client import LlmError
from content_studio.llm.providers.agy import AgyProvider

SCHEMA = {
    'type': 'object',
    'properties': {'cues': {'type': 'array', 'items': {'type': 'object', 'properties': {'id': {'type': 'integer'}}}}},
    'required': ['cues'],
}
MESSAGES = [{'role': 'system', 'content': 'Solo JSON.'}, {'role': 'user', 'content': 'corrige & arregla'}]


def _result(**result):
    return json.dumps({'event': 'init'}) + '\n' + json.dumps({'event': 'result', 'result': result})


def test_ac5_prompt_by_stdin_stream_json(fake_cli):
    """El pedido va por stdin como una línea stream-json; argv solo lleva -p= vacío y las banderas."""
    fake_cli.reply(_result(status='SUCCESS', response='{"cues": []}'))

    AgyProvider(fake_cli.cmd).send(MESSAGES, SCHEMA, 'gemini-4-neon-low')

    seen = fake_cli.seen()[0]
    argv = seen['argv']
    assert argv[0] == '-p=' and argv[argv.index('--input-format') + 1] == 'stream-json'
    assert argv[argv.index('--model') + 1] == 'gemini-4-neon-low'
    assert 'corrige' not in ' '.join(argv)
    line = json.loads(seen['stdin'])
    assert line['event'] == 'user' and line['message']['role'] == 'user'
    assert line['message']['content'].startswith('Solo JSON.') and line['message']['content'].endswith(
        'corrige & arregla'
    )


def test_ac5_reads_result_event(fake_cli):
    """La respuesta es el response del evento result."""
    fake_cli.reply(_result(status='SUCCESS', response='{"cues": [{"id": 2}]}\n'))

    assert AgyProvider(fake_cli.cmd).send(MESSAGES, SCHEMA, None).strip() == '{"cues": [{"id": 2}]}'


@pytest.mark.parametrize(
    ('error', 'code'),
    [
        ('authentication required', 'llm_not_logged_in'),
        ('RESOURCE_EXHAUSTED', 'llm_quota_exceeded'),
        ('x', 'llm_provider_failed'),
    ],
)
def test_ac5_error_status(fake_cli, error, code):
    """Un result que no es SUCCESS da el código según su error."""
    fake_cli.reply(_result(status='ERROR', response='', error=error), exit=1)

    with pytest.raises(LlmError) as raised:
        AgyProvider(fake_cli.cmd).send(MESSAGES, SCHEMA, None)

    assert raised.value.code == code


def test_ac5_status_lists_models(fake_cli):
    """agy models da los modelos; la sesión queda en None porque agy no la informa."""
    fake_cli.reply('Fetching available models...\ngemini-4-neon-low\tGemini 4 Neon (Low)\nclaude-x\tClaude X\n')

    status = AgyProvider(fake_cli.cmd).describe()

    assert status['installed'] is True and status['logged_in'] is None
    assert status['models'] == ['gemini-4-neon-low', 'claude-x']
