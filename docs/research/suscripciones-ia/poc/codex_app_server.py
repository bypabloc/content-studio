"""ChatGPT por `codex app-server`: JSON-RPC 2.0 por stdio con un proceso que vive entre pedidos (§2.2).

Ventaja sobre `codex exec`: el proceso queda caliente, expone la cuenta, los modelos y los límites de uso, y acepta
`outputSchema` por turno. La doc lo prohíbe en servicios comerciales u hospedados; aquí se mide para uso personal.
"""

from __future__ import annotations

import json
import queue
import subprocess
import tempfile
import threading
import time

from codex_cli import EXE
from common import STRICT_SCHEMA, SYSTEM, clean_env, grade, parse_json, task_prompt


class Rpc:
    """Cliente mínimo: escribe una petición por línea y separa respuestas (por id) de notificaciones."""

    def __init__(self) -> None:
        """Lanza `codex app-server` por stdio en una carpeta vacía y empieza a leer su salida."""
        self.cwd = tempfile.mkdtemp(prefix='cs-poc-app-')
        self.proc = subprocess.Popen(
            [EXE, 'app-server'],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            encoding='utf-8',
            env=clean_env(),
            cwd=self.cwd,
        )
        self.next_id, self.lines = 0, queue.Queue()
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self) -> None:
        for line in self.proc.stdout:
            if line.strip().startswith('{'):
                self.lines.put(json.loads(line))

    def call(self, method: str, params: dict | None = None, timeout: float = 60) -> dict:
        """La respuesta de `method`; las notificaciones que lleguen antes quedan en `seen`."""
        self.next_id += 1
        wanted = self.next_id
        self.proc.stdin.write(
            json.dumps({'jsonrpc': '2.0', 'id': wanted, 'method': method, 'params': params or {}}) + '\n'
        )
        self.proc.stdin.flush()
        deadline = time.monotonic() + timeout
        while True:
            message = self.lines.get(timeout=max(0.1, deadline - time.monotonic()))
            if message.get('id') == wanted and 'method' not in message:
                if 'error' in message:
                    raise RuntimeError(json.dumps(message['error'])[:300])
                return message['result']

    def wait(self, method: str, timeout: float = 240) -> tuple[dict, list[dict]]:
        """Espera la notificación `method` y devuelve también las anteriores (ítems del turno)."""
        seen, deadline = [], time.monotonic() + timeout
        while True:
            message = self.lines.get(timeout=max(0.1, deadline - time.monotonic()))
            seen.append(message)
            if message.get('method') == method:
                return message.get('params', {}), seen

    def close(self) -> None:
        """Termina el proceso."""
        self.proc.kill()


_rpc: Rpc | None = None


def _client() -> Rpc:
    global _rpc
    if _rpc is None:
        _rpc = Rpc()
        _rpc.call('initialize', {'clientInfo': {'name': 'content-studio-poc', 'version': '0.0.1'}})
        _rpc.proc.stdin.write(json.dumps({'jsonrpc': '2.0', 'method': 'initialized'}) + '\n')
        _rpc.proc.stdin.flush()
    return _rpc


def initialize_and_account() -> dict:
    """initialize + account/read: el tipo de cuenta y el plan, sin el correo."""
    start = time.perf_counter()
    account = _client().call('account/read', {'refreshToken': False}).get('account') or {}
    return {
        'ok': account.get('type') == 'chatgpt',
        'secs': round(time.perf_counter() - start, 1),
        'type': account.get('type'),
        'plan': account.get('planType'),
    }


def models() -> dict:
    """model/list: los modelos que la cuenta puede usar, para el selector de la app."""
    found = _client().call('model/list', {})
    names = [item.get('id') or item.get('model') for item in found.get('data', found.get('models', []))]
    return {'ok': bool(names), 'models': names[:12]}


def rate_limits() -> dict:
    """account/rateLimits/read: el porcentaje usado de la ventana, para mostrar la cuota en la app."""
    found = _client().call('account/rateLimits/read', {})
    snap = found.get('rateLimits') or {}
    windows = {
        key: {
            'used_percent': (snap.get(key) or {}).get('usedPercent'),
            'window_mins': (snap.get(key) or {}).get('windowDurationMins'),
        }
        for key in ('primary', 'secondary')
    }
    return {'ok': bool(snap), **windows}


def _turn(effort: str | None = None) -> dict:
    rpc = _client()
    start = time.perf_counter()
    thread = rpc.call(
        'thread/start',
        {
            'ephemeral': True,
            'sandbox': 'read-only',
            'cwd': rpc.cwd,
            'developerInstructions': SYSTEM,
            'approvalPolicy': 'never',
        },
    )
    params = {
        'threadId': thread['thread']['id'],
        'input': [{'type': 'text', 'text': task_prompt()}],
        'outputSchema': STRICT_SCHEMA,
    }
    if effort:
        params['effort'] = effort
    rpc.call('turn/start', params)
    done, seen = rpc.wait('turn/completed')
    texts = [
        m['params']['item'].get('text', '')
        for m in seen
        if m.get('method') == 'item/completed' and m['params'].get('item', {}).get('type') == 'agentMessage'
    ]
    status = (done.get('turn') or {}).get('status')
    return {
        'secs': round(time.perf_counter() - start, 1),
        'status': status,
        **grade(parse_json(texts[-1] if texts else '')),
    }


def turn_cold() -> dict:
    """Primer turno con outputSchema en un proceso recién abierto."""
    found = _turn()
    return {'ok': found['valid'], **found}


def turn_warm_low() -> dict:
    """Segundo turno en el mismo proceso, con effort low: lo que costaría cada sugerencia con el server caliente."""
    found = _turn('low')
    return {'ok': found['valid'], **found}


def shutdown() -> dict:
    """Cierra el proceso (la app lo apaga al salir o tras un rato sin uso)."""
    if _rpc:
        _rpc.close()
    return {'ok': True}


SCENARIOS = [initialize_and_account, models, rate_limits, turn_cold, turn_warm_low, shutdown]
