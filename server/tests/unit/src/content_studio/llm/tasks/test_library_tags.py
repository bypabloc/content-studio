"""Sugerir etiquetas, spec 056 AC-3: de 1 a 6, sin repetidas y con la grafía de las que ya existen."""

import json

import pytest

from content_studio.library import tags
from content_studio.llm.tasks import library_tags


@pytest.fixture
def item(conn, tmp_path):
    media = tmp_path / 'charla-cafe.wav'
    transcript = tmp_path / 'charla.json'
    transcript.write_text(json.dumps({'segments': [{'start': 0, 'end': 2, 'text': 'Hoy hablamos de café.'}]}))
    conn.execute(
        'INSERT INTO library_items (path, kind, origin, size, mtime, duration, media_type, indexed_at) '
        "VALUES (?, 'narration', 'watched', 1, 0, 2.0, 'audio', 'now')",
        (str(media),),
    )
    item_id = conn.execute('SELECT id FROM library_items').fetchone()[0]
    conn.execute(
        'INSERT INTO transcripts (source_path, source_mtime, source_size, json_path, model, language, created_at) '
        'VALUES (?, 0, 1, ?, ?, ?, ?)',
        (str(media), str(transcript), 'small', 'es', 'now'),
    )
    tags.add(conn, item_id, 'Tutorial')
    other = conn.execute(
        'INSERT INTO library_items (path, kind, origin, size, mtime, media_type, indexed_at) '
        "VALUES ('x.wav', 'music', 'watched', 1, 0, 'audio', 'now') RETURNING id"
    ).fetchone()[0]
    tags.add(conn, other, 'Café')
    return item_id


def test_ac3_prepare_reads_the_transcript(conn, item):
    """El contexto trae nombre, tipo, etiquetas del ítem, las que existen y la transcripción."""
    params, _ = library_tags.prepare(conn, {'item_id': item})

    context = params['item']
    assert context['name'] == 'charla-cafe.wav' and context['kind'] == 'narration'
    assert context['tags'] == ['Tutorial']
    assert 'Hoy hablamos de café.' in context['transcript']
    assert set(params['known_tags']) == {'Tutorial', 'Café'}


def test_ac3_reuses_spelling_and_limits(conn, item):
    """«café» toma la grafía «Café»; se quitan repetidas, numerales y las que el ítem ya tiene."""
    params, _ = library_tags.prepare(conn, {'item_id': item})
    answer = {'tags': ['café', '#Café', 'tutorial', 'bebidas', '  Bebidas '], 'title': 'Charla sobre café'}

    result = library_tags.run(params, lambda messages, rule, check=None: answer)

    assert result == {'item_id': item, 'tags': ['Café', 'bebidas'], 'title': 'Charla sobre café'}


def test_validate_needs_the_item(conn):
    """Un ítem que no existe no valida."""
    params, _ = library_tags.prepare(conn, {'item_id': 42})
    assert library_tags.validate(params) == [{'code': 'item_not_found', 'params': {'item_id': 42}}]
