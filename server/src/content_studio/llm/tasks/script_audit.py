"""Auditar el guion (spec 055, D-1): un informe con nota, gancho y hallazgos por párrafo, sin reescribir nada.

La duración no se le pide al modelo: la calcula `script_lint.estimate_seconds`. `check` rechaza un hallazgo con un
índice de párrafo que no existe (el cliente reintenta una vez con el error).
"""

from __future__ import annotations

from collections.abc import Callable

from content_studio.llm import prompts
from content_studio.llm.tasks.script_review import MAX_TEXT, PARAGRAPH
from content_studio.narration import script_lint

KINDS = ['hook', 'clarity', 'pacing', 'structure', 'claim', 'length', 'tone']
SEVERITIES = ['info', 'warn']
MAX_FINDINGS = 12
SCHEMA = {
    'type': 'object',
    'properties': {
        'summary': {'type': 'string', 'minLength': 1, 'maxLength': 600},
        'score': {'type': 'integer', 'minimum': 1, 'maximum': 10},
        'hook': {'type': 'string', 'minLength': 1, 'maxLength': 300},
        'findings': {
            'type': 'array',
            'maxItems': MAX_FINDINGS,
            'items': {
                'type': 'object',
                'properties': {
                    'index': {'type': 'integer', 'minimum': 0},
                    'kind': {'type': 'string', 'enum': KINDS},
                    'severity': {'type': 'string', 'enum': SEVERITIES},
                    'text': {'type': 'string', 'minLength': 1, 'maxLength': 300},
                },
                'required': ['index', 'kind', 'severity', 'text'],
            },
        },
    },
    'required': ['summary', 'score', 'hook', 'findings'],
}
Ask = Callable[..., dict]


def validate(params: dict) -> list[dict]:
    """El guion es un texto no vacío de tamaño razonable."""
    text = params.get('text')
    if not isinstance(text, str) or not text.strip() or len(text) > MAX_TEXT:
        return [{'code': 'invalid_text', 'params': {}}]
    return []


def checker(paragraphs: int) -> Callable[[dict], list[str]]:
    """La validación de los índices para un guion de `paragraphs` párrafos."""

    def check(answer: dict) -> list[str]:
        return [
            f'$.findings[{n}].index: there are only paragraphs 0 to {paragraphs - 1}'
            for n, item in enumerate(answer['findings'])
            if item['index'] >= paragraphs
        ]

    return check


def run(params: dict, ask: Ask) -> dict:
    """El informe del modelo, más la duración estimada y la cantidad de párrafos."""
    text = params['text'].strip()
    style = params.get('style') or 'expert'
    paragraphs = PARAGRAPH.split(text)
    numbered = '\n\n'.join(f'[{index}] {paragraph}' for index, paragraph in enumerate(paragraphs))
    seconds = script_lint.estimate_seconds(text, style)
    message = prompts.render(
        'script_audit', rules=prompts.guide_rules(), seconds=seconds, kinds=', '.join(KINDS), script=numbered
    )
    answer = ask([{'role': 'user', 'content': message}], SCHEMA, check=checker(len(paragraphs)))
    return {**answer, 'estimated_seconds': seconds, 'paragraphs': len(paragraphs)}
