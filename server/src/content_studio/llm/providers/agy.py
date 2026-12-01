"""Google AI Pro/Ultra (o cuenta gratis) por Antigravity CLI sin modificar, en modo headless (spec 042, D-4).

`agy -p` toma como prompt el argumento que le sigue y argv tiene tope en Windows: el pedido va por stdin en
`stream-json` (`{"event": "user", "message": {...}}`), con `-p=` vacío. Sin `--json-schema`: en la PoC sumaba
12k tokens por pedido; la validación propia de `client.ask` decide (WARNING 042-proveedores-suscripcion).
"""

from __future__ import annotations

import json

from content_studio.llm.client import LlmError
from content_studio.llm.providers import cli
from content_studio.llm.providers.base import NOT_LOGGED, Provider, fail, json_lines, missing, split

STREAM = ['-p=', '--input-format', 'stream-json', '--output-format', 'stream-json', '--disable-slash-commands']


class AgyProvider(Provider):
    """`agy` con la cuenta de Google del usuario; agy no tiene un comando de estado de la sesión."""

    id = 'agy'

    def __init__(self, prefix: list[str] | None = None) -> None:
        """`prefix` es el comando del CLI (por defecto, `agy` del PATH); las pruebas pasan uno falso."""
        self.prefix = prefix

    def _prefix(self) -> list[str] | None:
        if self.prefix is None:
            exe = cli.which('agy')
            return [exe] if exe else None
        return self.prefix

    def send(self, messages: list[dict], rule: dict, model: str | None) -> str:
        """El `response` del evento `result` con `status: SUCCESS`."""
        prefix = self._prefix()
        if prefix is None:
            raise LlmError('llm_provider_missing')
        system, prompt = split(messages)
        line = {'event': 'user', 'message': {'role': 'user', 'content': f'{system}\n\n{prompt}'}}
        done = cli.run([*prefix, *STREAM, *(['--model', model] if model else [])], json.dumps(line) + '\n')
        results = [e.get('result') or {} for e in json_lines(done.stdout) if e.get('event') == 'result']
        result = results[-1] if results else {}
        if result.get('status') != 'SUCCESS':
            raise fail(f'{result.get("error", "")}\n{done.stderr}')
        return str(result.get('response', ''))

    def status(self) -> dict:
        """`agy models`: los modelos de la cuenta; si pide login, sin sesión."""
        prefix = self._prefix()
        if prefix is None:
            return missing()
        try:
            done = cli.run([*prefix, 'models'], '', timeout=30)
        except LlmError:
            return {'installed': True, 'logged_in': None, 'plan': None, 'models': []}
        text = done.stdout + done.stderr
        if NOT_LOGGED.search(text):
            return {'installed': True, 'logged_in': False, 'plan': None, 'models': []}
        models = [line.split('\t')[0].strip() for line in done.stdout.splitlines() if '\t' in line]
        return {'installed': True, 'logged_in': None, 'plan': None, 'models': models}
