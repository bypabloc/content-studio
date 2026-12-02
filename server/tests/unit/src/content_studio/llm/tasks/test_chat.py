"""Un turno del chat, spec 057 AC-2 y AC-3: historial recortado, contexto resuelto y acciones validadas."""

import json

import pytest

from content_studio.db import chats, jobs
from content_studio.llm import client
from content_studio.llm.tasks import chat, job_diagnose


@pytest.fixture
def chat_id(conn):
    found = chats.create(conn)
    chats.append(conn, found, {'role': 'user', 'content': 'Hola'})
    return found


def test_ac2_trims_history_and_keeps_the_last():
    """Quedan los últimos 20 y caben en 24 000 caracteres; el último siempre va."""
    many = [{'role': 'user' if n % 2 == 0 else 'assistant', 'content': f'm{n}', 'at': 'x'} for n in range(30)]
    trimmed = chat.trim(many)
    assert len(trimmed) == 20 and trimmed[-1] == {'role': 'assistant', 'content': 'm29'}
    big = [{'role': 'user', 'content': 'a' * 20_000}, {'role': 'user', 'content': 'b' * 20_000}]
    assert chat.trim(big) == [{'role': 'user', 'content': 'b' * 20_000}]


def test_ac2_resolves_the_context_and_appends_the_reply(conn, chat_id, tmp_path, monkeypatch):
    """Con un trabajo de contexto, el turno lo manda y la respuesta queda en la conversación."""
    monkeypatch.setattr(job_diagnose, 'LOG_DIR', tmp_path)
    job_id = jobs.insert(conn, 'music', 'gpu', {})
    conn.execute('UPDATE chats SET context = ? WHERE id = ?', (json.dumps({'kind': 'job', 'job_id': job_id}), chat_id))
    params, _ = chat.prepare(conn, {'chat_id': chat_id})
    assert chat.validate(params) == []
    assert params['context']['job']['kind'] == 'music'
    seen = []

    def ask(messages, rule, check=None):
        seen.append(messages)
        return {'reply': ' Hola, ¿en qué te ayudo? ', 'actions': []}

    result = chat.run(params, ask)
    monkeypatch.setattr(chat.paths, 'db_path', lambda: tmp_path / 'base.db')
    chat.finish(params, tmp_path, result)

    assert seen[0][0]['role'] == 'system' and 'studio_make_music' in seen[0][0]['content']
    assert seen[0][1:] == [{'role': 'user', 'content': 'Hola'}]
    assert chats.get(conn, chat_id)['messages'][-1]['content'] == 'Hola, ¿en qué te ayudo?'


def test_ac2_validate(conn, chat_id):
    """Sin conversación, chat_not_found; si el último mensaje no es del usuario, no hay nada que responder."""
    missing, _ = chat.prepare(conn, {'chat_id': 99})
    assert chat.validate(missing) == [{'code': 'chat_not_found', 'params': {'chat_id': 99}}]
    chats.append(conn, chat_id, {'role': 'assistant', 'content': 'Hola.', 'actions': []})
    answered, _ = chat.prepare(conn, {'chat_id': chat_id})
    assert chat.validate(answered)[0]['code'] == 'invalid_text'


def test_ac3_an_invalid_action_retries(conn, chat_id, tmp_path):
    """Una música sin estilo o una ruta que no existe se rechazan; la segunda respuesta válida queda."""
    params, _ = chat.prepare(conn, {'chat_id': chat_id})
    good = {'tool': 'studio_make_music', 'arguments': json.dumps({'style': ['lofi-chill'], 'duration_s': 30})}
    replies = iter(
        [
            {'reply': 'Va.', 'actions': [{'tool': 'studio_make_music', 'arguments': '{}'}]},
            {'reply': 'Va.', 'actions': [good]},
        ]
    )
    sent = []

    def send(messages, rule, model):
        sent.append(messages)
        return json.dumps(next(replies))

    result = chat.run(params, lambda messages, rule, check=None: client.ask(send, messages, rule, check))

    assert result['actions'] == [
        {'tool': 'studio_make_music', 'arguments': {'style': ['lofi-chill'], 'duration_s': 30}}
    ]
    assert 'missing_style' in sent[1][-1]['content']
    missing = {
        'reply': 'x',
        'actions': [{'tool': 'studio_transcribe', 'arguments': json.dumps({'input_path': 'Z:/no.wav'})}],
    }
    assert 'input_not_found' in chat.check(missing)[0]
    assert (
        'not a JSON object'
        in chat.check({'reply': 'x', 'actions': [{'tool': 'studio_narrate', 'arguments': '[1]'}]})[0]
    )
