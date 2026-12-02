"""Auditar el guion, spec 055 AC-1: informe con nota, hallazgos por párrafo y la duración que calcula el código."""

from content_studio.llm import schema
from content_studio.llm.tasks import script_audit
from content_studio.narration import script_lint

TEXT = 'Hoy te muestro cómo ordenar tu escritorio.\n\nPrimero, saca todo lo que no usas.\n\nAl final, limpia.'


def _answer(**changes):
    answer = {
        'summary': 'Un guion claro y corto.',
        'score': 7,
        'hook': 'El gancho es directo.',
        'findings': [{'index': 1, 'kind': 'clarity', 'severity': 'warn', 'text': 'Di qué cosas sacar.'}],
    }
    return {**answer, **changes}


def test_ac1_audit_returns_score_findings_and_the_code_duration():
    """La duración no la dice el modelo: es la de script_lint para el estilo pedido."""
    seen = []

    def ask(messages, rule, check=None):
        seen.append((messages, rule, check))
        return _answer()

    result = script_audit.run({'text': TEXT, 'style': 'friendly'}, ask)

    assert result['score'] == 7 and result['summary'] == 'Un guion claro y corto.'
    assert result['findings'][0]['index'] == 1
    assert result['estimated_seconds'] == script_lint.estimate_seconds(TEXT, 'friendly')
    assert result['paragraphs'] == 3
    assert seen[0][1] is script_audit.SCHEMA
    assert '[1] Primero, saca todo lo que no usas.' in seen[0][0][0]['content']


def test_ac1_an_index_out_of_range_fails_the_check_so_the_client_retries():
    """Un hallazgo para el párrafo 5 de un guion de 3 no se acepta."""
    check = script_audit.checker(3)

    assert check(_answer()) == []
    assert check(_answer(findings=[{'index': 5, 'kind': 'hook', 'severity': 'info', 'text': 'x'}]))


def test_ac1_schema_limits_score_and_kinds():
    """La nota va de 1 a 10 y el tipo de hallazgo es del catálogo."""
    assert schema.validate(_answer(score=11), script_audit.SCHEMA)
    bad = _answer(findings=[{'index': 0, 'kind': 'otro', 'severity': 'warn', 'text': 'x'}])
    assert schema.validate(bad, script_audit.SCHEMA)
    assert schema.validate(_answer(), script_audit.SCHEMA) == []


def test_validate_requires_text():
    """Sin texto, invalid_text."""
    assert script_audit.validate({'text': ' '}) == [{'code': 'invalid_text', 'params': {}}]
    assert script_audit.validate({'text': TEXT}) == []
