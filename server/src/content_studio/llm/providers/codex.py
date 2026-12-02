"""ChatGPT Plus/Pro por `codex exec` con la sesión de Codex del usuario (spec 042, D-5, D-6 y D-10).

OpenAI no permite esta autenticación en servicios comerciales u hospedados: el proveedor lleva `personal_use_only`.
Se lanza el `codex.exe` nativo (el `.cmd` de npm pasa por cmd.exe) y antes se consulta `login status`, porque
sin sesión `exec` reintenta 20 s. `app-server` solo se usa para el plan y la lista de modelos.
"""

from __future__ import annotations

import json
import os
import queue
import subprocess
import tempfile
import threading
import time
from pathlib import Path

from content_studio.llm import quota, schema
from content_studio.llm.client import LlmError
from content_studio.llm.providers import cli
from content_studio.llm.providers.base import Provider, fail, json_lines, missing, split

EXEC = ['exec', '--json', '--ephemeral', '--skip-git-repo-check', '--sandbox', 'read-only', '--ignore-user-config']
RPC_TIMEOUT = 15.0


def native_exe(appdata: str | None = None) -> str | None:
    """El `codex.exe` que trae `@openai/codex` de npm, o el `codex` del PATH."""
    root = Path(appdata if appdata is not None else os.environ.get('APPDATA', '')) / 'npm/node_modules/@openai/codex'
    found = sorted(root.rglob('codex.exe')) if root.is_dir() else []
    return str(found[0]) if found else cli.which('codex')


def _rpc(prefix: list[str], calls: list[tuple[str, dict]], timeout: float = RPC_TIMEOUT) -> dict[str, dict]:
    """Habla JSON-RPC con un `codex app-server` efímero; devuelve el resultado de cada método que respondió.

    El proceso se cierra al terminar: con stdin cerrado de entrada no contesta, así que se escribe y se lee a la vez.
    """
    flags = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
    with tempfile.TemporaryDirectory(prefix='cs-llm-', ignore_cleanup_errors=True) as cwd:
        proc = subprocess.Popen(
            [*prefix, 'app-server'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            text=True, encoding='utf-8', errors='replace', env=cli.clean_env(), cwd=cwd, creationflags=flags,
        )  # fmt: skip
        lines: queue.Queue[dict] = queue.Queue()
        threading.Thread(target=_pump, args=(proc, lines), daemon=True).start()
        results: dict[str, dict] = {}
        deadline = time.monotonic() + timeout
        try:
            requests = [('initialize', {'clientInfo': {'name': 'content-studio', 'version': '1'}}), *calls]
            for number, (method, params) in enumerate(requests, start=1):
                _write(proc, {'jsonrpc': '2.0', 'id': number, 'method': method, 'params': params})
                if number == 1:
                    _write(proc, {'jsonrpc': '2.0', 'method': 'initialized'})
                while time.monotonic() < deadline:
                    try:
                        message = lines.get(timeout=max(0.05, deadline - time.monotonic()))
                    except queue.Empty:
                        break
                    if message.get('id') == number and 'method' not in message:
                        results[method] = message.get('result') or {}
                        break
        finally:
            proc.kill()
            proc.wait()
    return results


def _pump(proc: subprocess.Popen, lines: queue.Queue[dict]) -> None:
    for line in proc.stdout or []:
        for message in json_lines(line):
            lines.put(message)


def _write(proc: subprocess.Popen, message: dict) -> None:
    proc.stdin.write(json.dumps(message) + '\n')  # type: ignore[union-attr]
    proc.stdin.flush()  # type: ignore[union-attr]


def limits(found: dict) -> dict | None:
    """La cuota de `account/rateLimits/read` (spec 058, D-1): la ventana principal y la semanal, si vinieron."""
    snapshot = (found.get('account/rateLimits/read') or {}).get('rateLimits') or {}
    windows = [
        quota.window(
            quota.window_name(item.get('windowDurationMins')),
            item.get('usedPercent'),
            quota.iso(item.get('resetsAt')),
        )
        for item in (snapshot.get(key) for key in ('primary', 'secondary'))
        if isinstance(item, dict)
    ]
    return {'windows': windows, 'updated_at': quota.utc_now()} if windows else None


class CodexProvider(Provider):
    """`codex exec --json` con `--output-schema` estricto; la sesión la inicia el usuario con `codex login`."""

    id = 'codex'
    personal_use_only = True

    def __init__(self, prefix: list[str] | None = None) -> None:
        """`prefix` es el comando del CLI (por defecto, el `codex.exe` nativo); las pruebas pasan uno falso."""
        self.prefix = prefix

    def _prefix(self) -> list[str] | None:
        if self.prefix is None:
            exe = native_exe()
            return [exe] if exe else None
        return self.prefix

    def _logged_in(self, prefix: list[str]) -> bool:
        done = cli.run([*prefix, 'login', 'status'], '', timeout=30)
        return done.returncode == 0 and 'logged in' in (done.stdout + done.stderr).lower()

    def send(self, messages: list[dict], rule: dict, model: str | None) -> str:
        """El último `agent_message` del turno."""
        prefix = self._prefix()
        if prefix is None:
            raise LlmError('llm_provider_missing')
        if not self._logged_in(prefix):
            raise LlmError('llm_not_logged_in')
        system, prompt = split(messages)
        with tempfile.TemporaryDirectory(prefix='cs-llm-schema-', ignore_cleanup_errors=True) as folder:
            path = Path(folder) / 'schema.json'
            path.write_text(json.dumps(schema.strict(rule)), encoding='utf-8')
            args = [*EXEC, '--output-schema', str(path), *(['-m', model] if model else []), '-']
            done = cli.run([*prefix, *args], f'{system}\n\n{prompt}')
        events = json_lines(done.stdout)
        texts = [
            e['item'].get('text', '')
            for e in events
            if e.get('type') == 'item.completed' and (e.get('item') or {}).get('type') == 'agent_message'
        ]
        failed = [json.dumps(e) for e in events if e.get('type') in ('error', 'turn.failed')]
        if failed or not texts or done.returncode != 0:
            raise fail('\n'.join(failed) + '\n' + done.stderr)
        return texts[-1]

    def status(self) -> dict:
        """`login status` para la sesión; `app-server` para el plan y los modelos."""
        prefix = self._prefix()
        if prefix is None:
            return missing()
        try:
            logged = self._logged_in(prefix)
        except LlmError:
            return {'installed': True, 'logged_in': None, 'plan': None, 'models': []}
        if not logged:
            return {'installed': True, 'logged_in': False, 'plan': None, 'models': []}
        calls = [('account/read', {'refreshToken': False}), ('model/list', {}), ('account/rateLimits/read', {})]
        found = _rpc(prefix, calls)
        account = (found.get('account/read') or {}).get('account') or {}
        listed = (found.get('model/list') or {}).get('data') or []
        names = [item.get('id') or item.get('model') for item in listed if isinstance(item, dict)]
        plan = account.get('planType')
        models = [name for name in names if name]
        return {'installed': True, 'logged_in': True, 'plan': plan, 'models': models, 'quota': limits(found)}
