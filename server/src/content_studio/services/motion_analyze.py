"""Servicio `motion.analyze` (spec 049, D-2): medir un video de referencia en la cola, sin candado de GPU."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

RESOURCE = 'cpu'  # ffmpeg y stdlib: no carga modelos


def validate(params: dict[str, Any]) -> list[dict[str, Any]]:
    """El video debe existir y el umbral de escena, si viene, estar entre 0 y 1."""
    errors: list[dict[str, Any]] = []
    source = params.get('input')
    if not isinstance(source, str) or not Path(source).is_file():
        errors.append({'code': 'input_not_found', 'params': {'path': str(source)}})
    threshold = params.get('scene_threshold', 0.3)
    if isinstance(threshold, bool) or not isinstance(threshold, (int, float)) or not 0 < threshold < 1:
        errors.append({'code': 'invalid_scene_threshold', 'params': {'threshold': threshold}})
    return errors


def build_command(params: dict[str, Any], output_dir: Path) -> list[str]:
    """Comando de `analyze_main` con el video, el umbral y la carpeta del trabajo."""
    return [
        sys.executable,
        '-m',
        'content_studio.motion.analyze_main',
        '--input',
        str(params['input']),
        '--scene-threshold',
        str(params.get('scene_threshold', 0.3)),
        '--out-dir',
        str(output_dir),
    ]


def result(output_dir: Path) -> str | None:
    """El `result.json` del análisis para `jobs.result`; None si falta o no es JSON."""
    try:
        text = (output_dir / 'result.json').read_text(encoding='utf-8')
        json.loads(text)
    except (OSError, ValueError):
        return None
    return text
