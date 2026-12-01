"""Un CLI falso para las pruebas de los proveedores (spec 042): registra lo que recibe y responde lo pedido.

Variables: FAKE_CLI_RECORD (JSON donde anota argv, stdin, cwd, archivos del cwd y entorno, uno por línea),
FAKE_CLI_REPLY (stdout), FAKE_CLI_REPLIES (JSON con una respuesta por cada primer argumento), FAKE_CLI_EXIT,
FAKE_CLI_STDERR y FAKE_CLI_SLEEP.
"""

import json
import os
import sys
import time
from pathlib import Path


def rpc():
    """Un app-server falso: responde cada petición JSON-RPC con el resultado de FAKE_CLI_RPC para su método."""
    results = json.loads(os.environ['FAKE_CLI_RPC'])
    for line in sys.stdin:
        message = json.loads(line)
        if 'id' in message:
            sys.stdout.write(json.dumps({'id': message['id'], 'result': results.get(message['method'], {})}) + '\n')
            sys.stdout.flush()


def main():
    """Registra el pedido y responde."""
    if sys.argv[1:2] == ['app-server'] and os.environ.get('FAKE_CLI_RPC'):
        rpc()
        return
    stdin = sys.stdin.read()
    record = os.environ.get('FAKE_CLI_RECORD')
    if record:
        seen = {
            'argv': sys.argv[1:],
            'stdin': stdin,
            'cwd': os.getcwd(),
            'files': os.listdir(),
            'env': dict(os.environ),
        }
        for arg in sys.argv[1:]:
            if arg.endswith('.json') and os.path.isfile(arg):
                seen.setdefault('schemas', []).append(json.loads(Path(arg).read_text(encoding='utf-8')))
        with open(record, 'a', encoding='utf-8') as out:
            out.write(json.dumps(seen) + '\n')
    time.sleep(float(os.environ.get('FAKE_CLI_SLEEP', '0')))
    replies = json.loads(os.environ.get('FAKE_CLI_REPLIES', '{}'))
    first = sys.argv[1] if len(sys.argv) > 1 else ''
    reply = replies.get(first, os.environ.get('FAKE_CLI_REPLY', ''))
    if isinstance(reply, dict):
        sys.stderr.write(reply.get('stderr', ''))
        sys.stdout.write(reply.get('stdout', ''))
        sys.exit(int(reply.get('exit', 0)))
    sys.stdout.write(reply)
    sys.stderr.write(os.environ.get('FAKE_CLI_STDERR', ''))
    sys.exit(int(os.environ.get('FAKE_CLI_EXIT', '0')))


if __name__ == '__main__':
    main()
