"""Servicio `motion.still` (spec 051, D-1): cuadros fijos de una composición a la resolución final, sin el video.

Valida como `motion.render` más `frames` (1 a 6 cuadros dentro de la duración) y corre `render_main --still`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from content_studio.common import ffmpeg
from content_studio.motion import catalog
from content_studio.motion.render_main import TAIL_SECONDS
from content_studio.services import motion_render

RESOURCE = 'cpu'
MAX_FRAMES = 6
result = motion_render.result  # result.json con {'stills': [{'frame', 'path'}], 'width', 'height'}


def _last_frame(entry: dict, params: dict[str, Any]) -> int:
    """El último cuadro: con narración, su duración más el cierre (spec 050, AC-4); sin ella, el del catálogo."""
    if params.get('narration'):
        return round((ffmpeg.probe_duration(params['narration']) + TAIL_SECONDS) * entry['fps']) - 1
    return entry['durationInFrames'] - 1


def validate(params: dict[str, Any]) -> list[dict[str, Any]]:
    """Errores de `motion.render` y, si no hay, `invalid_still_frames` con el último cuadro válido."""
    errors = motion_render.validate(params)
    if errors:
        return errors
    entry = catalog.find(params['composition']) or {}
    last = _last_frame(entry, params)
    frames = params.get('frames')
    valid = (
        isinstance(frames, list)
        and 1 <= len(frames) <= MAX_FRAMES
        and all(type(frame) is int and 0 <= frame <= last for frame in frames)
    )
    return [] if valid else [{'code': 'invalid_still_frames', 'params': {'last': last}}]


def build_command(params: dict[str, Any], output_dir: Path) -> list[str]:
    """El comando de `motion.render` con `--still` y los cuadros separados por comas."""
    frames = ','.join(str(frame) for frame in params['frames'])
    return [*motion_render.build_command(params, output_dir), '--still', frames]
