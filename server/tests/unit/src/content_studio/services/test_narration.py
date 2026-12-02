"""Servicio de narración (spec 004, D-2): valida los parámetros de la cola y arma el comando del motor."""

from __future__ import annotations

import re
import sys

import pytest

from content_studio import paths
from content_studio.services import narration

VALID = {'model': 'qwen-0.6b', 'style': 'expert', 'text': 'Hola.'}


@pytest.fixture
def installed(tmp_path, monkeypatch):
    """Finge que el venv del motor existe: `installed()` mira la carpeta de datos."""
    monkeypatch.setattr(paths, 'NARRATION', tmp_path)
    (tmp_path / narration.ENGINES['qwen-0.6b'].venv).mkdir()


def test_build_command_runs_the_tts_module_with_the_job_folder_as_output(tmp_path):
    cmd = narration.build_command(VALID, tmp_path / 'job')

    assert cmd[0] == sys.executable
    assert cmd[cmd.index('-m') + 1] == 'content_studio.narration.tts'
    assert cmd[cmd.index('--model') + 1] == 'qwen-0.6b'
    assert cmd[cmd.index('--style') + 1] == 'expert'
    assert cmd[cmd.index('--text') + 1] == 'Hola.'
    assert cmd[cmd.index('--output') + 1] == str(tmp_path / 'job')


def test_profile_reaches_the_engine_command(tmp_path):
    cmd = narration.build_command({**VALID, 'profile': 'spec-010'}, tmp_path / 'job')

    assert cmd[cmd.index('--profile') + 1] == 'spec-010'


def test_unknown_profile_is_an_error(installed):
    assert narration.validate({**VALID, 'profile': 'no-existe'}) == [
        {'code': 'unknown_profile', 'params': {'profile': 'no-existe'}}
    ]


def test_an_existing_profile_is_valid(installed, tmp_path, monkeypatch):
    monkeypatch.setattr(paths, 'REFERENCE', tmp_path)
    (tmp_path / 'spec-010').mkdir()

    assert narration.validate({**VALID, 'profile': 'spec-010'}) == []


def test_valid_params_have_no_errors(installed):
    assert narration.validate(VALID) == []


@pytest.mark.parametrize(
    ('params', 'code'),
    [
        ({**VALID, 'model': 'nope'}, 'unknown_engine'),
        ({**VALID, 'style': 'nope'}, 'unknown_style'),
        ({'model': 'qwen-0.6b', 'style': 'expert'}, 'missing_text'),
        ({'model': 'qwen-0.6b', 'style': 'expert', 'file': ['a.txt', 'b.txt']}, 'one_script_per_job'),
    ],
)
def test_invalid_params_report_a_code(installed, params, code):
    assert [error['code'] for error in narration.validate(params)] == [code]


def test_engine_not_installed_is_reported(tmp_path, monkeypatch):
    monkeypatch.setattr(paths, 'NARRATION', tmp_path)  # sin venv

    assert [error['code'] for error in narration.validate(VALID)] == ['engine_not_installed']


def test_group_key_is_narration_and_twelve_hex_digits():
    assert re.fullmatch(r'narration:[0-9a-f]{12}', narration.group_key({'text': 'Hola.'}))


def test_group_key_ignores_the_spacing_of_the_text():
    assert narration.group_key({'text': 'Hola  mundo.'}) == narration.group_key({'text': ' Hola mundo.\n'})


def test_group_key_differs_for_other_text():
    assert narration.group_key({'text': 'Hola.'}) != narration.group_key({'text': 'Chao.'})


def test_a_single_file_groups_with_the_same_text(tmp_path):
    script = tmp_path / 'guion.txt'
    script.write_text('Hola.\n', encoding='utf-8')

    assert narration.group_key({'file': [str(script)]}) == narration.group_key({'text': 'Hola.'})


def test_a_job_over_several_files_has_no_group(tmp_path):
    assert narration.group_key({'file': [str(tmp_path / 'a.txt'), str(tmp_path / 'b.txt')]}) is None


def test_ac2_the_lexicon_setting_reaches_the_job_and_the_command(tmp_path):
    """AC-2 (spec 054): el léxico del ajuste va en los parámetros (params.json) y en el comando del motor."""
    import json

    from content_studio.db import settings
    from content_studio.db.connection import connect
    from content_studio.db.schema import migrate

    conn = connect(tmp_path / 'base.db')
    migrate(conn)
    params = {'model': 'qwen-1.7b', 'text': 'Usa SQL.'}
    assert 'lexicon' not in narration.prepare(conn, dict(params))[0]
    assert '--lexicon' not in narration.build_command(params, tmp_path)

    settings.set_value(conn, 'narration.lexicon', {'SQL': 'ese cu ele'})
    prepared = narration.prepare(conn, dict(params))[0]
    command = narration.build_command(prepared, tmp_path)

    assert prepared['lexicon'] == {'SQL': 'ese cu ele'}
    assert json.loads(command[command.index('--lexicon') + 1]) == {'SQL': 'ese cu ele'}
