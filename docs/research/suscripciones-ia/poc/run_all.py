"""Corre los escenarios: `uv run python docs/research/suscripciones-ia/poc/run_all.py [claude codex …]`.

Módulos: claude, codex, app_server, agy y siwc.

Usa la cuota real de las suscripciones con sesión iniciada en este equipo (pedidos chicos). Deja
`tmp/suscripciones-poc/report.json`; exit 1 si algún escenario falla.
"""

from __future__ import annotations

import importlib
import json
import sys
import traceback

from common import OUT

MODULES = {
    'claude': 'claude_cli',
    'codex': 'codex_cli',
    'app_server': 'codex_app_server',
    'agy': 'agy_cli',
    'siwc': 'siwc',
}


def main(argv: list[str]) -> int:
    """Corre los módulos pedidos (todos por defecto) y fusiona el resultado con el reporte anterior."""
    names = argv or list(MODULES)
    report_path = OUT / 'report.json'
    report = json.loads(report_path.read_text(encoding='utf-8')) if report_path.exists() else {}
    failed = 0
    for name in names:
        module = importlib.import_module(MODULES[name])
        report[name] = {}
        for scenario in module.SCENARIOS:
            try:
                found = scenario()
            except Exception as error:  # una prueba que revienta es un resultado, no un aborto
                found = {
                    'ok': False,
                    'error': f'{type(error).__name__}: {error}',
                    'trace': traceback.format_exc()[-800:],
                }
            report[name][scenario.__name__] = found
            failed += not found.get('ok')
            verdict = 'PASS' if found.get('ok') else 'FAIL'
            print(f'{verdict} {name}.{scenario.__name__} {json.dumps(found, ensure_ascii=False)[:300]}')
    OUT.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
