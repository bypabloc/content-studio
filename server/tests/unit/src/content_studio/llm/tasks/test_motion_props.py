"""Llenar una composición de motion, spec 056 AC-2: solo props de texto, validadas contra el esquema."""

import json

import pytest

from content_studio.llm import schema
from content_studio.llm.tasks import motion_props

PROPS = {
    'type': 'object',
    'properties': {
        'title': {'type': 'string', 'minLength': 1, 'maxLength': 60, 'default': 'Hola'},
        'kicker': {'type': 'string', 'maxLength': 40},
        'keywords': {'type': 'array', 'items': {'type': 'string', 'minLength': 1}},
        'beats': {'type': 'array', 'items': {'type': 'object', 'properties': {'word': {'type': 'integer'}}}},
        'accent': {'type': 'number'},
    },
}


@pytest.fixture
def catalog(tmp_path, monkeypatch):
    path = tmp_path / 'catalog.json'
    path.write_text(json.dumps([{'id': 'demo', 'props': PROPS}]), encoding='utf-8')
    monkeypatch.setattr(motion_props.catalog, 'FILE', path)
    return path


def test_ac2_only_text_props(catalog):
    """De las props del esquema quedan las de texto y las listas de textos, con sus límites."""
    fields = motion_props.text_fields(PROPS)

    assert set(fields) == {'title', 'kicker', 'keywords'}
    assert fields['title']['maxLength'] == 60 and 'default' not in fields['title']
    assert fields['keywords']['maxItems'] == motion_props.MAX_ITEMS


def test_ac2_validated_against_the_schema(conn, catalog):
    """prepare deja los campos; un título de más de 60 no cumple y el cliente reintenta; el resultado son las props."""
    params, _ = motion_props.prepare(conn, {'composition': 'demo', 'text': 'Un video sobre café.'})
    rule = motion_props.rule(params['fields'])
    answer = {'title': 'Café de la mañana', 'kicker': 'Rutina', 'keywords': ['café', 'mañana']}

    assert schema.validate({**answer, 'title': 'x' * 61}, rule)
    result = motion_props.run(params, lambda messages, rule, check=None: answer)
    assert result == {'composition': 'demo', 'props': answer}


def test_validate_needs_a_known_composition_and_text(conn, catalog):
    """Una composición que no existe o sin texto no valida."""
    unknown, _ = motion_props.prepare(conn, {'composition': 'nope', 'text': 'x'})
    assert motion_props.validate(unknown)[0]['code'] == 'unknown_composition'
    empty, _ = motion_props.prepare(conn, {'composition': 'demo', 'text': ''})
    assert motion_props.validate(empty)[0]['code'] == 'invalid_text'
