"""`studio llm` (spec 021): parámetros de las tareas y ayuda."""

import pytest

from content_studio.cli import llm
from content_studio.cli.main import build_parser


def test_help_lists_the_tasks(capsys):
    """La ayuda nombra las tareas del asistente."""
    with pytest.raises(SystemExit):
        build_parser().parse_args(['llm', '--help'])
    out = capsys.readouterr().out
    assert 'script-review' in out
    assert 'music-caption' in out


def test_script_review_reads_the_text_or_a_file(tmp_path):
    """--text o --file (UTF-8), --all y --model pasan a los parámetros del trabajo."""
    args = build_parser().parse_args(['llm', 'script-review', '--text', 'Hola.', '--all'])
    assert llm.params(args) == ('llm.script_review', {'text': 'Hola.', 'all': True})

    script = tmp_path / 'guion.txt'
    script.write_text('Tienes 24 horas.', encoding='utf-8')
    args = build_parser().parse_args(['llm', 'script-review', '--file', str(script), '--model', 'qwen3.5-9b'])
    assert llm.params(args) == ('llm.script_review', {'text': 'Tienes 24 horas.', 'all': False, 'model': 'qwen3.5-9b'})


def test_music_caption_takes_the_description():
    """La descripción en español es el único argumento obligatorio."""
    args = build_parser().parse_args(['llm', 'music-caption', 'piano tranquilo'])
    assert llm.params(args) == ('llm.music_caption', {'description': 'piano tranquilo'})


def test_a_failed_job_prints_its_error_code(tmp_path, monkeypatch, capsys):
    """Si el trabajo falla, sale con 1, el código en stdout (JSON) y su texto en stderr."""
    from content_studio.db import connection, jobs, schema

    db = tmp_path / 'base.db'
    conn = connection.connect(db)
    schema.migrate(conn)
    job_id = jobs.insert(conn, 'llm.music_caption', 'gpu', {'description': 'x'})
    jobs.update(conn, job_id, status='error', error_code='llm_not_installed')
    conn.close()
    monkeypatch.setattr(
        llm.submit, 'execute', lambda *a: {'job': job_id, 'status': 'error', 'output_dir': str(tmp_path)}
    )

    code = llm.run(build_parser().parse_args(['--db', str(db), 'llm', 'music-caption', 'piano']))

    assert code == 1
    captured = capsys.readouterr()
    assert '"error_code": "llm_not_installed"' in captured.out
    assert 'Motores' in captured.err or 'Engines' in captured.err


def test_a_done_job_prints_the_result(tmp_path, monkeypatch, capsys):
    """Si termina, imprime result.json tal cual."""
    (tmp_path / 'result.json').write_text('{"caption": "piano, no vocals"}', encoding='utf-8')
    monkeypatch.setattr(llm.submit, 'execute', lambda *a: {'job': 1, 'status': 'done', 'output_dir': str(tmp_path)})

    assert llm.run(build_parser().parse_args(['llm', 'music-caption', 'piano'])) == 0
    assert 'no vocals' in capsys.readouterr().out


def test_ac9_provider_flag():
    """--provider pasa a los params; uno desconocido es un error de argparse (2)."""
    args = build_parser().parse_args(['llm', 'script-review', '--text', 'Hola.', '--provider', 'claude'])
    assert llm.params(args) == ('llm.script_review', {'text': 'Hola.', 'all': False, 'provider': 'claude'})
    with pytest.raises(SystemExit) as error:
        build_parser().parse_args(['llm', 'music-caption', 'x', '--provider', 'nope'])
    assert error.value.code == 2


def test_ac9_providers_subcommand(tmp_path, monkeypatch, capsys):
    """studio llm providers imprime el estado en JSON en una línea y sale con 0."""
    import json

    fake = [{'id': name} for name in ('local', 'claude', 'codex', 'agy')]
    seen = {}

    def status_all(conn, root, refresh=False):
        seen['refresh'] = refresh
        return fake

    monkeypatch.setattr(llm.registry, 'status_all', status_all)

    code = llm.run(build_parser().parse_args(['--db', str(tmp_path / 'b.db'), 'llm', 'providers', '--refresh']))

    out = capsys.readouterr().out.strip()
    assert code == 0 and len(out.splitlines()) == 1
    assert [item['id'] for item in json.loads(out)] == ['local', 'claude', 'codex', 'agy']
    assert seen['refresh'] is True


def test_ac6_script_audit_and_diagnose():
    """Spec 055, AC-6: script-audit con --text o --file y --style; diagnose con el id del trabajo."""
    args = build_parser().parse_args(['llm', 'script-audit', '--text', 'Hola.', '--style', 'friendly'])
    assert llm.params(args) == ('llm.script_audit', {'text': 'Hola.', 'style': 'friendly'})
    args = build_parser().parse_args(['llm', 'diagnose', '12', '--provider', 'claude'])
    assert llm.params(args) == ('llm.job_diagnose', {'job_id': 12, 'provider': 'claude'})


def test_spec056_draft_motion_and_tags():
    """Spec 056: script-draft (tema, duración, notas y estilo), motion-props y tags con el id del ítem."""
    args = build_parser().parse_args(['llm', 'script-draft', '--topic', 'café', '--duration', '90', '--notes', 'corto'])
    assert llm.params(args) == ('llm.script_draft', {'topic': 'café', 'duration': 90, 'notes': 'corto'})
    args = build_parser().parse_args(['llm', 'motion-props', '--composition', 'demo', '--text', 'Un video'])
    assert llm.params(args) == ('llm.motion_props', {'composition': 'demo', 'text': 'Un video'})
    assert llm.params(build_parser().parse_args(['llm', 'tags', '7'])) == ('llm.library_tags', {'item_id': 7})


def test_ac5_chat_creates_the_conversation_and_prints_the_reply(tmp_path, monkeypatch, capsys):
    """Spec 057, AC-5: sin --chat crea una conversación con el mensaje; imprime chat_id y la respuesta."""
    import json

    from content_studio.db import chats, connection

    (tmp_path / 'result.json').write_text(json.dumps({'reply': 'Hola.', 'actions': []}), encoding='utf-8')
    seen = {}

    def execute(kind, values, db, main):
        seen.update(kind=kind, values=values)
        return {'job': 1, 'status': 'done', 'output_dir': str(tmp_path)}

    monkeypatch.setattr(llm.submit, 'execute', execute)
    db = tmp_path / 'b.db'

    code = llm.run(
        build_parser().parse_args(['--db', str(db), 'llm', 'chat', '--text', 'Hola', '--provider', 'claude'])
    )

    out = json.loads(capsys.readouterr().out)
    assert code == 0 and out['reply'] == 'Hola.'
    assert seen == {'kind': 'llm.chat', 'values': {'chat_id': out['chat_id'], 'provider': 'claude'}}
    conn = connection.connect(db)
    assert chats.get(conn, out['chat_id'])['messages'][0]['content'] == 'Hola'
    conn.close()
    assert llm.run(build_parser().parse_args(['--db', str(db), 'llm', 'chat', '--text', 'x', '--chat', '99'])) == 2
