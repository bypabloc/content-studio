"""Llenar las props de texto de una composición de motion (spec 056, D-2).

Solo se piden las props de tipo texto y las listas de textos del esquema de la composición
(`server/motion/catalog.json`): son las que un modelo llena bien y caben en los Structured Outputs estrictos. Las
demás quedan como el usuario las dejó.
"""

from __future__ import annotations

import json
import sqlite3
from collections.abc import Callable

from content_studio.llm import prompts
from content_studio.motion import catalog

MAX_TEXT = 4000
MAX_ITEMS = 8
LIMITS = ('minLength', 'maxLength', 'pattern', 'enum')
Ask = Callable[..., dict]


def _string(rule: dict) -> dict:
    return {'type': 'string', **{key: rule[key] for key in LIMITS if key in rule}}


def text_fields(props: dict) -> dict:
    """Las props de texto (con sus límites, sin `default`) y las listas de textos (con `maxItems`)."""
    found = {}
    for name, rule in (props.get('properties') or {}).items():
        if rule.get('type') == 'string':
            found[name] = _string(rule)
        elif rule.get('type') == 'array' and (rule.get('items') or {}).get('type') == 'string':
            found[name] = {
                'type': 'array',
                'items': _string(rule['items']),
                'maxItems': rule.get('maxItems', MAX_ITEMS),
            }
    return found


def rule(fields: dict) -> dict:
    """El schema de la respuesta: un objeto con todos los campos de texto."""
    return {'type': 'object', 'properties': fields, 'required': list(fields)}


def prepare(conn: sqlite3.Connection, params: dict) -> tuple[dict, None]:  # noqa: ARG001
    """Agrega los campos de texto de la composición (vacío si no existe)."""
    entry = catalog.find(str(params.get('composition') or ''), catalog.FILE)
    return {**params, 'fields': text_fields(entry['props']) if entry else {}}, None


def validate(params: dict) -> list[dict]:
    """La composición existe y tiene props de texto; el texto que la describe no está vacío."""
    if not params.get('fields'):
        return [{'code': 'unknown_composition', 'params': {'composition': str(params.get('composition'))}}]
    text = params.get('text')
    if not isinstance(text, str) or not text.strip() or len(text) > MAX_TEXT:
        return [{'code': 'invalid_text', 'params': {}}]
    return []


def run(params: dict, ask: Ask) -> dict:
    """Las props propuestas, para el formulario de Motion."""
    message = prompts.render(
        'motion_props',
        fields=json.dumps(params['fields'], ensure_ascii=False, indent=1),
        text=params['text'].strip(),
    )
    answer = ask([{'role': 'user', 'content': message}], rule(params['fields']))
    return {'composition': params['composition'], 'props': answer}
