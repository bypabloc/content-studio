"""Rutas del chat, spec 057 AC-4: crear, mensaje que encola el turno y acción que encola su trabajo una vez."""

from __future__ import annotations

from contextlib import closing

from content_studio.db import chats, connection


def _create(api, **body):
    return api.client.post('/llm/chats', json=body, headers=api.headers)


def test_ac4_message_queues_the_turn(api):
    """El mensaje queda en la conversación y se encola llm.chat con su id; la lista la muestra con su título."""
    chat = _create(api, context={'kind': 'text', 'text': 'Mi guion'}).json()
    assert chat['context'] == {'kind': 'text', 'text': 'Mi guion'}

    turn = api.client.post(
        f'/llm/chats/{chat["id"]}/messages', json={'content': ' ¿Qué música va? '}, headers=api.headers
    )

    assert turn.status_code == 201
    body = turn.json()
    assert body['job']['kind'] == 'llm.chat' and body['job']['params']['chat_id'] == chat['id']
    assert body['chat']['messages'][-1]['content'] == '¿Qué música va?'
    listed = api.client.get('/llm/chats', headers=api.headers).json()
    assert listed[0]['title'] == '¿Qué música va?'
    empty = api.client.post(f'/llm/chats/{chat["id"]}/messages', json={'content': ' '}, headers=api.headers)
    assert empty.json()['code'] == 'invalid_text'


def test_ac4_action_queues_once_and_then_409(api):
    """Una acción propuesta se encola con su trabajo; la segunda vez es 409; una que no existe, 404."""
    chat_id = _create(api).json()['id']
    source = api.tmp / 'voz.wav'
    source.write_bytes(b'RIFF')
    action = {
        'tool': 'studio_convert_media',
        'arguments': {'input_path': str(source), 'target': 'mp3'},
        'status': 'proposed',
    }
    with closing(connection.connect(api.tmp / 'base.db')) as conn:
        chats.append(conn, chat_id, {'role': 'user', 'content': 'música'})
        chats.append(conn, chat_id, {'role': 'assistant', 'content': 'Va.', 'actions': [action]})

    first = api.client.post(f'/llm/chats/{chat_id}/actions', json={'message': 1, 'action': 0}, headers=api.headers)
    again = api.client.post(f'/llm/chats/{chat_id}/actions', json={'message': 1, 'action': 0}, headers=api.headers)
    missing = api.client.post(f'/llm/chats/{chat_id}/actions', json={'message': 5, 'action': 0}, headers=api.headers)

    assert first.status_code == 201, first.json()
    job = first.json()['job']
    assert job['kind'] == 'media.convert' and job['params']['target'] == 'mp3'
    assert first.json()['chat']['messages'][1]['actions'][0] == {**action, 'status': 'queued', 'job_id': job['id']}
    assert again.status_code == 409 and again.json()['code'] == 'chat_action_done'
    assert missing.status_code == 404


def test_context_validation_get_and_delete(api):
    """Un contexto sin su dato es 422; get y delete de una que no existe, 404."""
    bad = _create(api, context={'kind': 'job'})
    assert bad.status_code == 422 and bad.json()['code'] == 'invalid_chat_context'
    chat_id = _create(api, title='Hola').json()['id']
    assert api.client.get(f'/llm/chats/{chat_id}', headers=api.headers).json()['title'] == 'Hola'
    assert api.client.delete(f'/llm/chats/{chat_id}', headers=api.headers).status_code == 204
    assert api.client.get(f'/llm/chats/{chat_id}', headers=api.headers).status_code == 404
    assert api.client.delete(f'/llm/chats/{chat_id}', headers=api.headers).status_code == 404


def test_an_action_whose_file_is_gone_is_422(api):
    """Si la ruta de la acción ya no existe, build_job la rechaza con su código."""
    chat_id = _create(api).json()['id']
    action = {'tool': 'studio_transcribe', 'arguments': {'input_path': str(api.tmp / 'no.wav')}, 'status': 'proposed'}
    with closing(connection.connect(api.tmp / 'base.db')) as conn:
        chats.append(conn, chat_id, {'role': 'assistant', 'content': 'Va.', 'actions': [action]})

    found = api.client.post(f'/llm/chats/{chat_id}/actions', json={'message': 0, 'action': 0}, headers=api.headers)

    assert found.status_code == 422 and found.json()['code'] == 'input_not_found'
