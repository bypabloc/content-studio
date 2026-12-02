"""GET /motion/compositions (spec 051, AC-3)."""

import pytest

from content_studio.api.routes import motion


@pytest.mark.parametrize('ready', [True, False])
def test_ac3_compositions_route(api, monkeypatch, ready):
    """AC-3: el catálogo con id, tema, formatos, requires, duración y esquema, y si el motor está listo."""
    monkeypatch.setattr(motion.engine, 'ready', lambda: ready)

    response = api.client.get('/motion/compositions', headers=api.headers)

    assert response.status_code == 200
    body = response.json()
    assert body['engine_ready'] is ready
    by_id = {item['id']: item for item in body['compositions']}
    assert set(by_id) >= {'violet-night-catalog', 'violet-night-narrated'}
    narrated = by_id['violet-night-narrated']
    assert set(narrated) == {'id', 'theme', 'formats', 'requires', 'duration_s', 'fps', 'props'}
    assert narrated['requires'] == ['narration', 'words']
    assert narrated['duration_s'] == 10
    assert narrated['props']['type'] == 'object'
    assert by_id['violet-night-catalog']['formats'][0] == '9x16'


def test_ac3_requires_the_token(api):
    assert api.client.get('/motion/compositions').status_code == 401
