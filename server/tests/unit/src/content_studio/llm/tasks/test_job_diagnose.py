"""Diagnosticar un trabajo fallido, spec 055 AC-2: el error y la cola del log, causa y pasos."""

import pytest

from content_studio.db import jobs
from content_studio.llm.tasks import job_diagnose


@pytest.fixture
def failed(conn, tmp_path, monkeypatch):
    monkeypatch.setattr(job_diagnose, 'LOG_DIR', tmp_path)
    job_id = jobs.insert(conn, 'narration', 'gpu', {'model': 'qwen-0.6b', 'text': 'Hola'})
    jobs.update(conn, job_id, status='error', error_code='process_failed', error_detail='CUDA out of memory')
    lines = [f'line {n}' for n in range(500)] + ['torch.OutOfMemoryError: CUDA out of memory']
    (tmp_path / f'{job_id}.log').write_text('\n'.join(lines), encoding='utf-8')
    return job_id


def test_ac2_prepare_adds_the_error_and_the_tail_of_the_log(conn, failed):
    """El contexto trae tipo, params, error y las últimas líneas del log, sin pasar de 8000 caracteres."""
    params, group = job_diagnose.prepare(conn, {'job_id': failed})

    job = params['job']
    assert group is None
    assert (job['kind'], job['status'], job['error_code']) == ('narration', 'error', 'process_failed')
    assert job['error_detail'] == 'CUDA out of memory'
    assert job['log'].endswith('torch.OutOfMemoryError: CUDA out of memory')
    assert 'line 0\n' not in job['log']
    assert len(job['log']) <= job_diagnose.MAX_LOG
    assert job['params']['model'] == 'qwen-0.6b'


def test_ac2_only_failed_jobs_validate(conn, failed):
    """Un trabajo que no existe o no falló no se diagnostica."""
    done = jobs.insert(conn, 'music', 'gpu', {})
    jobs.update(conn, done, status='done')

    assert job_diagnose.validate(job_diagnose.prepare(conn, {'job_id': failed})[0]) == []
    assert job_diagnose.validate(job_diagnose.prepare(conn, {'job_id': done})[0])[0]['code'] == 'job_not_failed'
    missing = job_diagnose.validate(job_diagnose.prepare(conn, {'job_id': 999})[0])
    assert missing == [{'code': 'job_not_found', 'params': {'job_id': 999}}]


def test_ac2_run_returns_cause_and_steps(conn, failed):
    """El resultado es la respuesta del modelo: causa, de 1 a 5 pasos y si reintentar sirve."""
    answer = {'cause': 'Faltó VRAM.', 'steps': ['Cierra otras apps.', 'Usa qwen-0.6b.'], 'retry': True}
    seen = []

    def ask(messages, rule, check=None):
        seen.append(messages[0]['content'])
        return answer

    result = job_diagnose.run(job_diagnose.prepare(conn, {'job_id': failed})[0], ask)

    assert result == {**answer, 'job_id': failed}
    assert 'CUDA out of memory' in seen[0] and 'narration' in seen[0]


def test_context_of_a_missing_log_is_empty(conn, tmp_path, monkeypatch):
    """Sin log, el contexto igual trae el error."""
    monkeypatch.setattr(job_diagnose, 'LOG_DIR', tmp_path)
    job_id = jobs.insert(conn, 'music', 'gpu', {})
    jobs.update(conn, job_id, status='error', error_code='process_failed')

    assert job_diagnose.context(conn, job_id)['log'] == ''
