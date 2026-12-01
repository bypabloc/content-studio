"""El CLI falso de los proveedores (spec 042): un ejecutable que registra lo que recibe."""

import json
import sys
from pathlib import Path

import pytest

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
