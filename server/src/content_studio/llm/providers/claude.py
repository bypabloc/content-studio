"""Claude Pro/Max por el `claude` oficial sin modificar (spec 042, D-3 y D-4; investigación §3.2).

Aislado con las banderas medidas en las PoC (1,7k tokens y 3,5 s, frente a 42k y 11 s sin aislar); nunca `--bare`,
que no lee el login de la suscripción.
"""

from __future__ import annotations

import json

from content_studio.llm.client import LlmError
from content_studio.llm.providers import cli
from content_studio.llm.providers.base import Provider, fail, json_lines, missing, split

ISOLATED = [
    '--tools',
    '',
    '--strict-mcp-config',
    '--setting-sources',
    '',
    '--no-session-persistence',
    '--disable-slash-commands',
]
MODELS = ['haiku', 'sonnet', 'opus']  # alias estables del CLI


class ClaudeProvider(Provider):
    """`claude -p --output-format json` con `--json-schema`; la sesión la inicia el usuario con `/login`."""

    id = 'claude'

    def __init__(self, prefix: list[str] | None = None) -> None:
        """`prefix` es el comando del CLI (por defecto, `claude` del PATH); las pruebas pasan uno falso."""
        self.prefix = prefix

    def _prefix(self) -> list[str] | None:
        if self.prefix is None:
            exe = cli.which('claude')
            return [exe] if exe else None
        return self.prefix

    def command(self, system: str, rule: dict, model: str | None) -> list[str]:
        """Los argumentos de `claude` para un pedido (el prompt va por stdin)."""
        args = ['-p', '--output-format', 'json', *ISOLATED, '--system-prompt', system]
        args += ['--json-schema', json.dumps(rule)]
        return args + (['--model', model] if model else [])

    def send(self, messages: list[dict], rule: dict, model: str | None) -> str:
        """La salida estructurada (`structured_output`) o, si no viene, el texto de `result`."""
        prefix = self._prefix()
        if prefix is None:
            raise LlmError('llm_provider_missing')
        system, prompt = split(messages)
        done = cli.run([*prefix, *self.command(system, rule, model)], prompt)
        bodies = json_lines(done.stdout)
        body = bodies[-1] if bodies else None
        if body is None or body.get('is_error') or done.returncode != 0:
            raise fail(f'{(body or {}).get("result", "")}\n{done.stdout}\n{done.stderr}')
        if body.get('structured_output') is not None:
            return json.dumps(body['structured_output'], ensure_ascii=False)
        return str(body.get('result', ''))

    def status(self) -> dict:
        """`claude auth status`: si hay sesión y el tipo de suscripción; el correo no sale de aquí."""
        prefix = self._prefix()
        if prefix is None:
            return missing()
        try:
            done = cli.run([*prefix, 'auth', 'status'], '', timeout=30)
        except LlmError:  # un estado que no se pudo leer (timeout) no rompe la lista
            return {'installed': True, 'logged_in': None, 'plan': None, 'models': MODELS}
        bodies = json_lines(done.stdout)
        body = bodies[-1] if bodies else {}
        logged = body.get('loggedIn') if isinstance(body.get('loggedIn'), bool) else None
        return {'installed': True, 'logged_in': logged, 'plan': body.get('subscriptionType'), 'models': MODELS}
