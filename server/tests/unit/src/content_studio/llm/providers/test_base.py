"""Lo común de los proveedores, spec 042 D-1: mensajes a un turno, JSONL y el código de cada error."""

import pytest

from content_studio.llm.providers import base


def test_split_uses_the_default_system_without_one():
    """Sin mensajes system, el CLI recibe la instrucción de responder solo JSON."""
    system, prompt = base.split([{'role': 'user', 'content': 'hola'}])
    assert system == base.DEFAULT_SYSTEM and prompt == 'hola'


def test_json_lines_skips_noise():
    """Las líneas que no son JSON (avisos del CLI) se ignoran."""
    assert base.json_lines('Reconnecting...\n{"a": 1}\n{roto\n{"b": 2}') == [{'a': 1}, {'b': 2}]


@pytest.mark.parametrize(
    ('text', 'code'),
    [
        ('Not logged in · Please run /login', 'llm_not_logged_in'),
        ('401 Unauthorized', 'llm_not_logged_in'),
        ('You hit your usage limit', 'llm_quota_exceeded'),
        ('error 429 too many requests', 'llm_quota_exceeded'),
        ('segfault', 'llm_provider_failed'),
    ],
)
def test_fail_maps_the_cli_message(text, code):
    """Lo que dice el CLI decide el código; el genérico guarda las últimas líneas para el log."""
    error = base.fail(text)
    assert error.code == code
    if code == 'llm_provider_failed':
        assert error.problems == ['segfault']
