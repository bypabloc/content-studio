"""Lo común de los proveedores del asistente (spec 042, D-1 y D-2).

Un proveedor es un transporte: `send(messages, rule, model)` devuelve el texto de la respuesta y `client.ask` lo
valida y reintenta. `status()` dice si está instalado, con sesión, su plan y sus modelos, sin el correo ni tokens.
"""

from __future__ import annotations

import json
import re

from content_studio.llm.client import LlmError

DEFAULT_SYSTEM = 'Answer only with the requested JSON, with no other text and no code fences.'
QUOTA = re.compile(r'usage.?limit|rate.?limit|quota|resource_exhausted|too many requests|\b429\b', re.I)
NOT_LOGGED = re.compile(r'not logged in|run /login|authentication required|log ?in required|unauthorized', re.I)
LABELS = {'user': 'User', 'assistant': 'Assistant'}


class Provider:
    """Un proveedor: su id, si es solo para uso personal o experimental, `send` y `status`."""

    id = ''
    personal_use_only = False
    experimental = False

    def send(self, messages: list[dict], rule: dict, model: str | None) -> str:
        """El texto de la respuesta a `messages`, que debe cumplir `rule`."""
        raise NotImplementedError

    def status(self) -> dict:
        """Instalado, sesión (`True`, `False` o `None` si no se sabe), plan y modelos."""
        raise NotImplementedError

    def describe(self) -> dict:
        """El estado con los campos fijos del proveedor."""
        return {
            'id': self.id,
            'personal_use_only': self.personal_use_only,
            'experimental': self.experimental,
            'quota': None,
            **self.status(),
        }


def missing() -> dict:
    """El estado de un proveedor cuyo programa no está."""
    return {'installed': False, 'logged_in': None, 'plan': None, 'models': []}


def split(messages: list[dict]) -> tuple[str, str]:
    r"""Los mensajes `system` juntos y el resto como un solo texto (los CLIs reciben un turno).

    >>> split([{'role': 'system', 'content': 'S'}, {'role': 'user', 'content': 'hola'}])
    ('S', 'hola')
    >>> turns = [{'role': 'user', 'content': 'a'}, {'role': 'assistant', 'content': 'b'}]
    >>> split([*turns, {'role': 'user', 'content': 'c'}])[1]
    'User:\na\n\nAssistant:\nb\n\nUser:\nc'
    """
    system = '\n\n'.join(m['content'] for m in messages if m['role'] == 'system') or DEFAULT_SYSTEM
    rest = [m for m in messages if m['role'] != 'system']
    if len(rest) == 1:
        return system, rest[0]['content']
    return system, '\n\n'.join(f'{LABELS.get(m["role"], m["role"])}:\n{m["content"]}' for m in rest)


def json_lines(text: str) -> list[dict]:
    """Los objetos JSON de una salida JSONL (las demás líneas se ignoran), o el único objeto si viene indentado."""
    try:
        whole = json.loads(text)
    except ValueError:
        whole = None
    if isinstance(whole, dict):
        return [whole]
    found = []
    for line in text.splitlines():
        line = line.strip()
        if line.startswith('{'):
            try:
                found.append(json.loads(line))
            except ValueError:
                continue
    return found


def fail(text: str) -> LlmError:
    """El error que corresponde a lo que dijo el CLI: sin sesión, sin cuota o un fallo genérico con el detalle."""
    if NOT_LOGGED.search(text):
        return LlmError('llm_not_logged_in')
    if QUOTA.search(text):
        return LlmError('llm_quota_exceeded')
    return LlmError('llm_provider_failed', [line for line in text.strip().splitlines()[-5:] if line])
