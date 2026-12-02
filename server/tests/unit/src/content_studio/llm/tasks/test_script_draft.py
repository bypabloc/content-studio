"""Escribir un guion desde un tema, spec 056 AC-1: sin cifras y con la duración pedida (±35 %)."""

from content_studio.llm import schema
from content_studio.llm.tasks import script_draft
from content_studio.narration import script_lint

WORDS = ' '.join(['palabra'] * 150)  # 150 palabras ≈ 58 s con expert


def test_ac1_draft_without_digits_and_with_the_duration():
    """El resultado trae título, texto, la duración estimada por el código y los avisos del linter."""
    text = f'Hoy te cuento algo. {WORDS}.'
    seen = []

    def ask(messages, rule, check=None):
        seen.append((messages[0]['content'], rule, check))
        return {'title': 'Ordenar el escritorio', 'text': text}

    result = script_draft.run({'topic': 'ordenar el escritorio', 'duration': 60}, ask)

    assert result['title'] == 'Ordenar el escritorio' and result['text'] == text
    assert result['estimated_seconds'] == script_lint.estimate_seconds(text, 'expert')
    assert result['issues'] == len(script_lint.lint(text))
    assert 'ordenar el escritorio' in seen[0][0] and '60' in seen[0][0]
    assert seen[0][1] is script_draft.SCHEMA


def test_ac1_check_rejects_digits_and_a_wrong_length():
    """Cifras o una duración fuera de ±35 % hacen reintentar con el motivo."""
    check = script_draft.checker(60, 'expert')

    assert check({'title': 't', 'text': f'Hoy. {WORDS}.'}) == []
    assert any('digits' in problem for problem in check({'title': 't', 'text': f'Son 24 horas. {WORDS}.'}))
    assert any('seconds' in problem for problem in check({'title': 't', 'text': 'Muy corto.'}))


def test_validate_topic_and_duration():
    """El tema es un texto corto y la duración va de 15 a 600 s."""
    assert script_draft.validate({'topic': 'algo', 'duration': 60}) == []
    assert script_draft.validate({'topic': ' ', 'duration': 60})[0]['code'] == 'invalid_text'
    assert script_draft.validate({'topic': 'algo', 'duration': 5})[0]['code'] == 'invalid_draft_duration'
    assert schema.validate({'title': '', 'text': 'x'}, script_draft.SCHEMA)
