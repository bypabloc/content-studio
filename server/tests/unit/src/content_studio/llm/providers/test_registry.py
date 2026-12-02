"""Registro de proveedores, spec 042 AC-6 y AC-8: estado de todos, caché y resolución por tarea."""

import json

from content_studio.db import settings
from content_studio.llm.providers import registry


def _fake_all(monkeypatch, fake_cli, calls):
    for name in ('claude', 'codex', 'agy'):
        kind = registry.PROVIDERS[name]

        def factory(kind=kind):
            calls.append(kind.id)
            return kind(fake_cli.cmd)

        monkeypatch.setitem(registry.PROVIDERS, name, factory)


def test_ac6_every_provider_reports_status(fake_cli, monkeypatch, conn, tmp_path):
    """Cada proveedor trae los campos fijos; codex lleva personal_use_only."""
    fake_cli.replies({'auth': {'stdout': json.dumps({'loggedIn': True, 'subscriptionType': 'max'})}})
    _fake_all(monkeypatch, fake_cli, [])

    found = {item['id']: item for item in registry.status_all(conn, tmp_path, refresh=True)}

    assert list(found) == ['local', 'claude', 'codex', 'agy', 'chatgpt']
    for item in found.values():
        fixed = {'id', 'installed', 'logged_in', 'plan', 'models', 'personal_use_only', 'experimental', 'quota'}
        assert set(item) == fixed | ({'state', 'plan_usage'} if item['id'] == 'chatgpt' else set())
    assert found['codex']['personal_use_only'] is True
    assert found['claude']['plan'] == 'max'


def test_ac6_missing_cli(monkeypatch):
    """Sin el ejecutable, installed false y sin modelos, sin excepción."""
    monkeypatch.setattr(registry.ClaudeProvider, '_prefix', lambda self: None)

    status = registry.ClaudeProvider().describe()

    assert status['installed'] is False and status['models'] == []


def test_ac6_status_cached(fake_cli, monkeypatch, conn, tmp_path):
    """Dos consultas seguidas lanzan los CLIs una vez; refresh los relanza."""
    calls = []
    _fake_all(monkeypatch, fake_cli, calls)

    registry.status_all(conn, tmp_path, refresh=True)
    registry.status_all(conn, tmp_path)
    assert len(calls) == 3
    registry.status_all(conn, tmp_path, refresh=True)
    assert len(calls) == 6


def test_ac8_resolve_by_group(conn):
    """El grupo de la tarea elige el proveedor; el modelo sale de llm.model.<proveedor>; lo explícito gana."""
    assert registry.resolve(conn, 'subtitles_correct', {}) == ('local', None)
    settings.set_value(conn, 'llm.provider.subtitles', 'claude')
    settings.set_value(conn, 'llm.model.claude', 'haiku')
    assert registry.resolve(conn, 'subtitles_translate', {}) == ('claude', 'haiku')
    assert registry.resolve(conn, 'script_review', {}) == ('local', None)
    assert registry.resolve(conn, 'subtitles_correct', {'provider': 'agy', 'model': 'm'}) == ('agy', 'm')
    settings.set_value(conn, 'llm.provider.subtitles', 'nope')
    assert registry.resolve(conn, 'subtitles_correct', {}) == ('local', None)


def test_ac3_general_group_uses_its_provider(conn):
    """Spec 055, AC-3: llm.provider.general decide el proveedor del diagnóstico; auditar sigue al grupo script."""
    settings.set_value(conn, 'llm.provider.general', 'claude')
    settings.set_value(conn, 'llm.provider.script', 'codex')

    assert registry.resolve(conn, 'job_diagnose', {})[0] == 'claude'
    assert registry.resolve(conn, 'script_audit', {})[0] == 'codex'
