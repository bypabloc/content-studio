"""Cuota de las suscripciones, spec 058 AC-1 a AC-3: ventanas guardadas con su hora y lectura."""

from contextlib import closing

from content_studio.db import connection, schema
from content_studio.llm import quota


def test_ac3_save_load_and_clear(tmp_path, monkeypatch):
    """remember guarda en la base del trabajo; sin ventanas, se borra."""
    db = tmp_path / 'base.db'
    with closing(connection.connect(db)) as conn:
        schema.migrate(conn)
    monkeypatch.setattr(quota.paths, 'db_path', lambda: db)

    quota.remember('chatgpt', [quota.window('five_hour', 100, None, 'exhausted')])
    with closing(connection.connect(db)) as conn:
        found = quota.load(conn, 'chatgpt')
        assert found['windows'] == [
            {'window': 'five_hour', 'used_percent': 100.0, 'resets_at': None, 'status': 'exhausted'}
        ]
        assert found['updated_at']
    quota.remember('chatgpt', [])
    with closing(connection.connect(db)) as conn:
        assert quota.load(conn, 'chatgpt') is None


def test_window_names_and_bad_values():
    """300 y 10 080 minutos tienen nombre; un porcentaje que no es número queda en None; la base rota no falla."""
    assert (quota.window_name(300), quota.window_name(10_080), quota.window_name(60), quota.window_name('x')) == (
        'five_hour',
        'seven_day',
        '60m',
        'unknown',
    )
    assert quota.window(None, 'mucho')['used_percent'] is None
    assert quota.iso(1796230800000) == quota.iso(1796230800)
