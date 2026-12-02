"""`studio engines` (spec 012 y 048 AC-3): acciones, catálogo y aceptación de la licencia."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

import content_studio.cli.engines as engines_cli
import content_studio.cli.main as cli_main
from content_studio.cli import submit
from content_studio.cli.main import main
from content_studio.db import connection, schema


@pytest.fixture
def db(tmp_path) -> str:
    path = tmp_path / 'base.db'
    conn = connection.connect(path)
    schema.migrate(conn)
    conn.close()
    return str(path)


@pytest.fixture
def checkout(monkeypatch, tmp_path):
    monkeypatch.setattr(cli_main, 'main_checkout', lambda start: tmp_path)
    monkeypatch.setattr(engines_cli, 'main_checkout', lambda start: tmp_path)
    return tmp_path


def test_engines_verify_runs_the_gpu_service(monkeypatch, db, checkout):
    sent = []
    monkeypatch.setattr(submit, 'run', lambda kind, params, database, root: sent.append((kind, params)) or 0)

    assert main(['--db', db, 'engines', 'verify', 'qwen-0.6b']) == 0

    assert sent == [('engine.verify', {'engine': 'qwen-0.6b'})]


def test_engines_actions_use_the_matching_services(monkeypatch, db, checkout):
    sent = []
    monkeypatch.setattr(submit, 'run', lambda kind, params, database, root: sent.append((kind, params)) or 0)

    assert main(['engines', 'install', 'qwen-0.6b', '--db', db]) == 0
    assert main(['engines', 'repair', 'qwen-0.6b', '--db', db]) == 0
    assert main(['engines', 'uninstall', 'qwen-0.6b', '--force', '--db', db]) == 0

    assert sent == [
        ('engine.install', {'engine': 'qwen-0.6b', 'repair': False}),
        ('engine.install', {'engine': 'qwen-0.6b', 'repair': True}),
        ('engine.uninstall', {'engine': 'qwen-0.6b', 'force': True}),
    ]


def test_ac3_accept_license_flag(monkeypatch, db, checkout, capsys):
    """Spec 048 AC-3: sin --accept-license sale con 2 y engine_license_required; con el flag guarda el setting."""
    from content_studio.db import settings

    sent = []
    monkeypatch.setattr(submit, 'run', lambda kind, params, database, root: sent.append((kind, params)) or 0)

    assert main(['engines', 'install', 'remotion', '--db', db]) == 2
    assert 'engine_license_required' in capsys.readouterr().err
    assert sent == []

    assert main(['engines', 'install', 'remotion', '--accept-license', '--db', db]) == 0
    assert 'remotion.dev/license' in capsys.readouterr().out
    conn = connection.connect(Path(db))
    assert settings.get(conn, 'license.accepted.remotion') is True
    conn.close()
    assert sent == [('engine.install', {'engine': 'remotion', 'repair': False})]


def test_engines_list_prints_the_catalog(monkeypatch, db, capsys):
    monkeypatch.setattr(engines_cli.installer, 'list_engines', lambda conn, root: [{'engine': 'qwen-0.6b'}])

    assert main(['engines', 'list', '--db', db]) == 0

    assert json.loads(capsys.readouterr().out) == [{'engine': 'qwen-0.6b'}]
