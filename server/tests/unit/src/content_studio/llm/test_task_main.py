"""Proceso de una tarea del asistente, spec 021 D-2: lee params.json, llama al modelo y deja result.json."""

import json

from content_studio.llm import task_main
from content_studio.llm.client import LlmError


def test_writes_the_result_next_to_the_params(tmp_path, monkeypatch):
    """El resultado de la tarea queda en result.json de la carpeta del trabajo; exit 0."""
    (tmp_path / 'params.json').write_text(json.dumps({'description': 'piano'}), encoding='utf-8')
    asked = {}

    def fake_chat(url, messages, rule, sampling, extra=None, check=None, timeout=120.0, stats=None):
        asked.update(url=url, sampling=sampling, extra=extra)
        return {'caption': 'soft piano', 'key': 'C Major', 'bpm': 80, 'time_signature': '4'}

    monkeypatch.setattr(task_main.client, 'chat', fake_chat)

    code = task_main.main(['music_caption', str(tmp_path), '--url', 'http://llm', '--model', 'qwen3.5-9b'])

    assert code == 0
    result = json.loads((tmp_path / 'result.json').read_text(encoding='utf-8'))
    assert result['caption'] == 'soft piano, no vocals'
    assert asked['url'] == 'http://llm'
    assert asked['extra'] == {'chat_template_kwargs': {'enable_thinking': False}}


def test_an_llm_error_exits_with_its_code(tmp_path, monkeypatch, capsys):
    """Un error del modelo sale con su código de salida y el código en stderr, para la cola."""
    (tmp_path / 'params.json').write_text(json.dumps({'description': 'piano'}), encoding='utf-8')

    def fail(*args, **kwargs):
        raise LlmError('llm_invalid_output', ['$.titles: longer than 100'])

    monkeypatch.setattr(task_main.client, 'chat', fail)

    code = task_main.main(['music_caption', str(tmp_path), '--url', 'http://llm', '--model', 'gemma-4-e4b'])

    assert code == task_main.EXIT_CODES['llm_invalid_output']
    err = capsys.readouterr().err
    assert 'llm_invalid_output' in err and '$.titles: longer than 100' in err


def test_ac7_runs_with_provider(tmp_path, monkeypatch):
    """Con --provider, la tarea pregunta por el transporte del proveedor (con su modelo) y deja result.json."""
    (tmp_path / 'params.json').write_text(json.dumps({'description': 'piano'}), encoding='utf-8')
    asked = []

    class Fake:
        def send(self, messages, rule, model):
            asked.append(model)
            return json.dumps({'caption': 'soft piano', 'key': 'C Major', 'bpm': 80, 'time_signature': '4'})

    monkeypatch.setattr(task_main.registry, 'create', lambda name: Fake())

    code = task_main.main(['music_caption', str(tmp_path), '--provider', 'claude', '--model', 'haiku'])

    assert code == 0 and asked == ['haiku']
    assert json.loads((tmp_path / 'result.json').read_text(encoding='utf-8'))['bpm'] == 80


def test_ac7_new_error_codes():
    """Los errores de los proveedores salen con 34 a 37."""
    codes = {name: task_main.EXIT_CODES[name] for name in ('llm_provider_missing', 'llm_not_logged_in')}
    assert codes == {'llm_provider_missing': 34, 'llm_not_logged_in': 35}
    assert task_main.EXIT_CODES['llm_quota_exceeded'] == 36 and task_main.EXIT_CODES['llm_provider_failed'] == 37
