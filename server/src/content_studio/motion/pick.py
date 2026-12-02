"""Color exacto de puntos de un cuadro (spec 049): un píxel por punto, leído con ffmpeg."""

from __future__ import annotations

import subprocess
from pathlib import Path

from content_studio.common import ffmpeg


class OutOfFrame(ValueError):
    """Un punto cae fuera del cuadro; lleva los datos para el mensaje `pick_out_of_frame`."""

    def __init__(self, x: int, y: int, width: int, height: int) -> None:
        """Guarda el punto y el tamaño del cuadro."""
        super().__init__(f'{x},{y} outside {width}x{height}')
        self.params = {'x': x, 'y': y, 'width': width, 'height': height}


def command(video: Path | str, t: float, x: int, y: int) -> list[str]:
    """ffmpeg que escribe el píxel (x, y) del cuadro en `t` como RGB de 24 bits."""
    crop = f'format=rgb24,crop=1:1:{x}:{y}'  # en yuv420p el croma no deja recortar un solo píxel
    return ['ffmpeg', '-v', 'error', '-ss', str(t), '-i', str(video), '-frames:v', '1', '-vf', crop]


def pick(video: Path | str, t: float, points: list[tuple[int, int]]) -> list[dict]:
    """`{'t', 'x', 'y', 'hex'}` por punto; valida todos contra el tamaño del video antes de leer."""
    width, height = ffmpeg.video_size(video)
    for x, y in points:
        if not (0 <= x < width and 0 <= y < height):
            raise OutOfFrame(x, y, width, height)
    out = []
    for x, y in points:
        raw = [*command(video, t, x, y), '-f', 'rawvideo', '-pix_fmt', 'rgb24', 'pipe:1']
        data = subprocess.run(raw, capture_output=True, check=True, stdin=subprocess.DEVNULL).stdout
        out.append({'t': t, 'x': x, 'y': y, 'hex': '#{:02X}{:02X}{:02X}'.format(*data[:3])})
    return out
