"""Runner de CLIs de los proveedores, spec 042 AC-2: stdin, carpeta vacía, entorno limpio y errores."""

import os
import sys

import pytest

from content_studio.llm.client import LlmError
from content_studio.llm.providers import cli


def test_ac2_prompt_goes_by_stdin(fake_cli):
    """El texto del usuario llega entero por stdin y nunca por argv."""
    tricky = 'a & b | c "d" %PATH% $(whoami)'
    fake_cli.reply('ok')

    done = cli.run([*fake_cli.cmd, '-p'], tricky)

    seen = fake_cli.seen()[0]
    assert done.stdout == 'ok'
    assert seen['stdin'] == tricky
    assert tricky not in ' '.join(seen['argv'])


def test_ac2_runs_in_an_empty_temp_dir(fake_cli):
    """El CLI corre en una carpeta temporal vacía, no en la del server (sin CLAUDE.md ni AGENTS.md)."""
    fake_cli.reply('ok')

    cli.run(fake_cli.cmd, '')

    seen = fake_cli.seen()[0]
    assert os.path.normcase(seen['cwd']) != os.path.normcase(os.getcwd())
    assert seen['files'] == []


def test_ac2_env_without_claude_code(fake_cli, monkeypatch):
    """El hijo no ve las variables de una sesión de Claude Code (anidar cambia el modo); el PATH sí."""
    monkeypatch.setenv('CLAUDECODE', '1')
    monkeypatch.setenv('CLAUDE_CODE_ENTRYPOINT', 'cli')
    fake_cli.reply('ok')

    cli.run(fake_cli.cmd, '', env={'EXTRA_FOR_TEST': 'x'})

    env = fake_cli.seen()[0]['env']
    assert 'CLAUDECODE' not in env and 'CLAUDE_CODE_ENTRYPOINT' not in env
    assert env.get('PATH') and env['EXTRA_FOR_TEST'] == 'x'


def test_ac2_timeout_and_missing(fake_cli, monkeypatch, tmp_path):
    """Un CLI que tarda más que el timeout da llm_timeout; uno que no existe, llm_provider_missing."""
    monkeypatch.setenv('FAKE_CLI_SLEEP', '5')
    with pytest.raises(LlmError) as error:
        cli.run(fake_cli.cmd, '', timeout=0.5)
    assert error.value.code == 'llm_timeout'

    with pytest.raises(LlmError) as error:
        cli.run([str(tmp_path / 'no-such-cli.exe')], '')
    assert error.value.code == 'llm_provider_missing'


def test_ac2_which_finds_python():
    """which devuelve la ruta de un ejecutable del PATH o None."""
    assert cli.which(os.path.basename(sys.executable)) or cli.which('python')
    assert cli.which('no-such-cli-042') is None
