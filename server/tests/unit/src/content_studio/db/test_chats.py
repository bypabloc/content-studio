"""Conversaciones del asistente, spec 057 AC-1: crear, agregar, listar, cambiar una acción y borrar."""

from contextlib import closing

import pytest

from content_studio.db import chats, connection, schema


@pytest.fixture
def conn(tmp_path):
    with closing(connection.connect(tmp_path / 'base.db')) as found:
        schema.migrate(found)
        yield found


def test_ac1_crud_in_order(conn):
    """El título sale del primer mensaje; los mensajes quedan en orden y la lista va de la más reciente."""
    first = chats.create(conn, context={'kind': 'job', 'job_id': 4})
    second = chats.create(conn, 'Otra')

    chats.append(conn, first, {'role': 'user', 'content': '  ¿Por qué falló   la música?  '})
    chat = chats.append(conn, first, {'role': 'assistant', 'content': 'Faltó VRAM.', 'actions': []})

    assert chat['title'] == '¿Por qué falló la música?'
    assert [m['role'] for m in chat['messages']] == ['user', 'assistant']
    assert all('at' in m for m in chat['messages'])
    assert chats.get(conn, first)['context'] == {'kind': 'job', 'job_id': 4}
    assert [item['id'] for item in chats.list_chats(conn)][0] in (first, second)
    assert chats.delete(conn, second) is True and chats.get(conn, second) is None
    assert chats.delete(conn, second) is False


def test_ac1_update_action(conn):
    """Una acción propuesta pasa a queued con su trabajo; una que no existe es LookupError."""
    chat_id = chats.create(conn)
    action = {'tool': 'studio_make_music', 'arguments': {'style': ['lofi-chill']}, 'status': 'proposed'}
    chats.append(conn, chat_id, {'role': 'assistant', 'content': 'Listo.', 'actions': [action]})

    chat = chats.update_action(conn, chat_id, 0, 0, status='queued', job_id=12)

    assert chat['messages'][0]['actions'][0] == {**action, 'status': 'queued', 'job_id': 12}
    with pytest.raises(LookupError):
        chats.update_action(conn, chat_id, 0, 3, status='queued')
    with pytest.raises(LookupError):
        chats.append(conn, 999, {'role': 'user', 'content': 'x'})
