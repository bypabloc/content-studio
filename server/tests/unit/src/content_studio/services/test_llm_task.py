"""Servicios de las tareas del asistente, spec 021 D-2."""

import sys

import pytest

from content_studio.db import connection, jobs, schema, settings
from content_studio.jobs import queue
from content_studio.services import llm_task
from content_studio.services.registry import SERVICES


def test_every_task_is_a_gpu_service():
    """Cada tarea es un trabajo llm.<tarea> con recurso gpu y sus códigos de error."""
    for name in llm_task.TASKS:
        service = SERVICES[f'llm.{name}']
        assert service.RESOURCE == 'gpu'
        assert service.ERROR_CODES[llm_task.EXIT_CODES['llm_invalid_output']] == 'llm_invalid_output'


def test_build_command_passes_the_url_and_model_from_the_worker(tmp_path):
    """El worker agrega llm_url y llm_model; el comando corre task_main con la carpeta del trabajo."""
    command = SERVICES['llm.music_caption'].build_command(
        {'description': 'piano', 'llm_url': 'http://127.0.0.1:9', 'llm_model': 'gemma-4-e4b'}, tmp_path
    )

    assert command[:3] == [sys.executable, '-m', 'content_studio.llm.task_main']
    assert command[3:] == ['music_caption', str(tmp_path), '--url', 'http://127.0.0.1:9', '--model', 'gemma-4-e4b']


def test_validate_delegates_to_the_task():
    """La validación es la de la tarea."""
    assert SERVICES['llm.music_caption'].validate({'description': ''})
    assert SERVICES['llm.script_review'].validate({'text': 'Hola.'}) == []


@pytest.fixture
def conn(tmp_path):
    db = connection.connect(tmp_path / 'base.db')
    schema.migrate(db)
    yield db
    db.close()


def test_ac8_provider_from_group_setting(conn):
    """Sin provider en los params, sale de llm.provider.<grupo> y el modelo de llm.model.<proveedor>."""
    service = SERVICES['llm.script_review']
    assert service.prepare(conn, {'text': 'Hola.'})[0]['provider'] == 'local'
    settings.set_value(conn, 'llm.provider.script', 'claude')
    settings.set_value(conn, 'llm.model.claude', 'haiku')
    params, _ = service.prepare(conn, {'text': 'Hola.'})
    assert params == {'text': 'Hola.', 'provider': 'claude', 'model': 'haiku'}


def test_ac8_explicit_provider_wins_and_unknown_is_rejected(conn):
    """Un provider en los params gana; uno desconocido no pasa la validación."""
    settings.set_value(conn, 'llm.provider.music', 'claude')
    service = SERVICES['llm.music_caption']
    assert service.prepare(conn, {'description': 'piano', 'provider': 'agy'})[0]['provider'] == 'agy'
    assert service.validate({'description': 'piano', 'provider': 'nope'}) == [
        {'code': 'invalid_llm_provider', 'params': {'provider': 'nope'}}
    ]


def test_ac7_resource_by_provider(conn):
    """Con local el trabajo va a la cola de la GPU; con una suscripción, a la de CPU (sin candado)."""
    local = queue.enqueue(conn, 'llm.script_review', {'text': 'Hola.'})
    cloud = queue.enqueue(conn, 'llm.script_review', {'text': 'Hola.', 'provider': 'claude'})
    assert jobs.get(conn, local)['resource'] == 'gpu'
    assert jobs.get(conn, cloud)['resource'] == 'cpu'
    assert jobs.get(conn, cloud)['params']['provider'] == 'claude'


def test_ac7_command_by_provider(tmp_path):
    """Con una suscripción, --provider y --model si hay, sin --url."""
    build = SERVICES['llm.script_review'].build_command
    command = build({'text': 'x', 'provider': 'claude', 'model': 'haiku'}, tmp_path)
    assert command[5:] == ['--provider', 'claude', '--model', 'haiku']
    assert build({'text': 'x', 'provider': 'agy'}, tmp_path)[5:] == ['--provider', 'agy']
