"""Etapa `lint`: ruff check y ruff format --check sobre los `.py` del changeset (spec 003, D-1)."""

from __future__ import annotations

import subprocess
from pathlib import Path

from .. import paths

ORDERS = (['check'], ['format', '--check'])
LINE_MAX = 24_000  # caracteres de rutas por llamada: Windows corta la línea de comando en 32.767 (WinError 206)


def batches(args: list[str], limit: int = LINE_MAX) -> list[list[str]]:
    """Las rutas en lotes cuya suma de largos (con un espacio) no pasa de `limit`.

    >>> batches(['aa', 'bb', 'cc'], limit=6)
    [['aa', 'bb'], ['cc']]
    >>> batches([])
    []
    """
    out: list[list[str]] = []
    size = limit + 1
    for arg in args:
        if size + len(arg) + 1 > limit:
            out.append([])
            size = 0
        out[-1].append(arg)
        size += len(arg) + 1
    return out


def _arg(path: Path) -> str:
    """Ruta relativa a la raíz con barras normales: así ruff aplica los per-file-ignores en Windows."""
    try:
        return path.relative_to(paths.ROOT).as_posix()
    except ValueError:
        return str(path)


def run(files: list[Path]) -> dict:
    """Un dict `{"stage", "status", "detail"}`; `pass` sin `.py` que revisar."""
    py = [_arg(f) for f in files if f.suffix == '.py']
    problems = []
    for order in ORDERS:
        for chunk in batches(py):
            done = subprocess.run(
                ['uv', 'run', 'ruff', *order, '--config', str(paths.ROOT / 'pyproject.toml'), *chunk],
                cwd=paths.ROOT,
                capture_output=True,
                encoding='utf-8',
                errors='replace',
            )
            if done.returncode:
                problems.append((done.stdout + done.stderr).strip())
    return {'stage': 'lint', 'status': 'fail' if problems else 'pass', 'detail': '\n'.join(problems)}
