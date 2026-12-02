"""Servicio `motion.render` (spec 048, D-12): render de una composición de Remotion en la cola, sin candado de GPU.

El trabajo corre `content_studio.motion.render_main` y deja `<composición>-<formato>.mp4` y `result.json`.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from content_studio.motion import catalog, engine

RESOURCE = 'cpu'  # Chrome headless y ffmpeg: no carga modelos


def validate(params: dict[str, Any]) -> list[dict[str, Any]]:
    """Errores como {'code', 'params'}: composición, formato, props y motor instalado."""
    composition = params.get('composition')
    entry = catalog.find(composition) if isinstance(composition, str) else None
    if entry is None:
        return [{'code': 'unknown_composition', 'params': {'composition': str(composition)}}]
    errors: list[dict[str, Any]] = []
    fmt = params.get('format', entry['formats'][0])
    if fmt not in entry['formats']:
        errors.append({'code': 'unknown_motion_format', 'params': {'format': str(fmt)}})
    if not isinstance(params.get('props', {}), dict):
        errors.append({'code': 'invalid_motion_props', 'params': {}})
    if not engine.ready():
        errors.append({'code': 'motion_engine_missing', 'params': {}})
    return errors


def build_command(params: dict[str, Any], output_dir: Path) -> list[str]:
    """Comando de `render_main` con la composición, el formato (por defecto el primero del catálogo) y las props."""
    composition = params['composition']
    entry = catalog.find(composition) or {'formats': ['9x16']}  # validate ya rechazó una composición desconocida
    fmt = params.get('format') or entry['formats'][0]
    return [
        sys.executable,
        '-m',
        'content_studio.motion.render_main',
        '--composition',
        composition,
        '--format',
        fmt,
        '--props',
        json.dumps(params.get('props', {}), ensure_ascii=False),
        '--out-dir',
        str(output_dir),
    ]


def result(output_dir: Path) -> str | None:
    """El `result.json` del render para `jobs.result`; None si falta o no es JSON."""
    try:
        text = (output_dir / 'result.json').read_text(encoding='utf-8')
        json.loads(text)
    except (OSError, ValueError):
        return None
    return text
