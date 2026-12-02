"""Hojas de contacto y tiras de cuadros con ffmpeg (spec 049): para que image-reader mire el video entero."""

from __future__ import annotations

import math
from pathlib import Path

SHEET_SECONDS = 15  # 30 cuadros a 2 por segundo en un mosaico de 6×5
STRIP_BEFORE = 6  # la tira empieza 6 cuadros antes del corte y muestra 12 seguidos


def contact_commands(video: Path, duration: float, folder: Path) -> list[list[str]]:
    """Una hoja por cada 15 s del video."""
    return [
        ['ffmpeg', '-y', '-v', 'error', '-ss', str(SHEET_SECONDS * n), '-t', str(SHEET_SECONDS), '-i', str(video)]
        + ['-vf', 'fps=2,scale=270:-1,tile=6x5', '-frames:v', '1', str(folder / f'contact-{n}.png')]
        for n in range(max(1, math.ceil(duration / SHEET_SECONDS)))
    ]


def strip_commands(video: Path, cuts: list[dict], fps: float, folder: Path) -> list[list[str]]:
    """Una tira de 12 cuadros alrededor de cada corte, a la tasa original."""
    return [
        ['ffmpeg', '-y', '-v', 'error', '-ss', f'{max(0.0, cut["t"] - STRIP_BEFORE / fps):.3f}', '-i', str(video)]
        + ['-vf', 'scale=360:-1,tile=6x2', '-frames:v', '1', str(folder / f'strip-{n}.png')]
        for n, cut in enumerate(cuts)
    ]
