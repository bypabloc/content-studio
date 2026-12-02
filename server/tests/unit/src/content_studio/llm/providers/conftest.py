"""El CLI falso de los proveedores (spec 042): un ejecutable que registra lo que recibe."""

import json
import sys
from pathlib import Path

import pytest

from content_studio.db import connection, schema

FAKE = Path(__file__).with_name('fake_cli.py')


class Fake:
    """Arma el comando del CLI falso y lee lo que recibió."""

    def __init__(self, tmp_path, monkeypatch):
        self.record = tmp_path / 'record.jsonl'
        self.monkeypatch = monkeypatch
        monkeypatch.setenv('FAKE_CLI_RECORD', str(self.record))

    @property
    def cmd(self):
        return [sys.executable, str(FAKE)]

    def reply(self, stdout='', exit=0, stderr=''):
        self.monkeypatch.setenv('FAKE_CLI_REPLY', stdout)
        self.monkeypatch.setenv('FAKE_CLI_EXIT', str(exit))
        self.monkeypatch.setenv('FAKE_CLI_STDERR', stderr)

    def replies(self, by_first_arg):
        """Una respuesta por subcomando (p. ej. {'login': {...}, 'exec': {...}})."""
        self.monkeypatch.setenv('FAKE_CLI_REPLIES', json.dumps(by_first_arg))

    def seen(self):
        if not self.record.exists():
            return []
        return [json.loads(line) for line in self.record.read_text(encoding='utf-8').splitlines()]


@pytest.fixture
def fake_cli(tmp_path, monkeypatch):
    """Un CLI falso con su registro."""
    return Fake(tmp_path, monkeypatch)


@pytest.fixture
def conn(tmp_path):
    """Una base nueva con el esquema."""
    db = connection.connect(tmp_path / 'base.db')
    schema.migrate(db)
    yield db
    db.close()


@pytest.fixture(autouse=True)
def no_status_cache(monkeypatch):
    """Cada prueba empieza sin el estado cacheado de los proveedores."""
    from content_studio.llm.providers import registry

    monkeypatch.setattr(registry, '_cache', None)


@pytest.fixture(autouse=True)
def quota_calls(monkeypatch):
    """La cuota (spec 058) se anota aquí en vez de en la base del checkout."""
    from content_studio.llm import quota

    calls = []
    monkeypatch.setattr(quota, 'remember', lambda provider, windows: calls.append((provider, windows)))
    return calls
