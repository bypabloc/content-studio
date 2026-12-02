"""Escribir un guion desde un tema (spec 056, D-1): el modelo escribe y el linter decide si sirve.

`check` rechaza un guion con cifras (regla 13) o con una duración estimada fuera de ±35 % de la pedida; el cliente
reintenta una vez con el motivo. El resultado es una propuesta: el editor solo cambia si el usuario la usa.
"""

from __future__ import annotations

from collections.abc import Callable

from content_studio.llm import prompts
from content_studio.narration import script_lint

MIN_SECONDS, MAX_SECONDS = 15, 600
MAX_TOPIC, MAX_NOTES = 500, 1000
TOLERANCE = 0.35
SCHEMA = {
    'type': 'object',
    'properties': {
        'title': {'type': 'string', 'minLength': 1, 'maxLength': 80},
        'text': {'type': 'string', 'minLength': 1, 'maxLength': 12_000},
    },
    'required': ['title', 'text'],
}
Ask = Callable[..., dict]


def validate(params: dict) -> list[dict]:
    """Un tema corto y una duración de 15 a 600 s."""
    topic, notes = params.get('topic'), params.get('notes', '')
    if not isinstance(topic, str) or not topic.strip() or len(topic) > MAX_TOPIC:
        return [{'code': 'invalid_text', 'params': {}}]
    if not isinstance(notes, str) or len(notes) > MAX_NOTES:
        return [{'code': 'invalid_text', 'params': {}}]
    duration = params.get('duration')
    if (
        isinstance(duration, bool)
        or not isinstance(duration, (int, float))
        or not MIN_SECONDS <= duration <= MAX_SECONDS
    ):
        return [{'code': 'invalid_draft_duration', 'params': {'min': MIN_SECONDS, 'max': MAX_SECONDS}}]
    return []


def target_words(seconds: float, style: str) -> int:
    """Las palabras que caben en `seconds` con la velocidad del estilo."""
    probe = script_lint.estimate_seconds(' '.join(['palabra'] * 100), style) or 1.0
    return round(seconds / probe * 100)


def checker(seconds: float, style: str) -> Callable[[dict], list[str]]:
    """Sin cifras y con la duración pedida, medida con `script_lint`."""

    def check(answer: dict) -> list[str]:
        text = answer['text']
        found = []
        if script_lint.NUMBER.search(script_lint._visible(text)):
            found.append('$.text: digits remain; write every number in words (rule 13)')
        estimated = script_lint.estimate_seconds(text, style)
        if abs(estimated - seconds) > TOLERANCE * seconds:
            words = target_words(seconds, style)
            found.append(f'$.text: lasts {estimated} seconds; it must last about {seconds} seconds (~{words} words)')
        return found

    return check


def run(params: dict, ask: Ask) -> dict:
    """Título y guion, con su duración estimada y la cantidad de avisos del linter."""
    style = params.get('style') or 'expert'
    seconds = float(params['duration'])
    message = prompts.render(
        'script_draft',
        rules=prompts.guide_rules(),
        topic=params['topic'].strip(),
        notes=(params.get('notes') or '').strip() or '-',
        seconds=int(seconds),
        words=target_words(seconds, style),
    )
    answer = ask([{'role': 'user', 'content': message}], SCHEMA, check=checker(seconds, style))
    text = answer['text'].strip()
    return {
        'title': answer['title'].strip(),
        'text': text,
        'estimated_seconds': script_lint.estimate_seconds(text, style),
        'issues': len(script_lint.lint(text)),
    }
