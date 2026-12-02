"""Réplica contra referencia (spec 049, D-4): ΔE CIE76 de los colores y cociente de la duración de escena."""

from __future__ import annotations

import json
import math
import statistics
from pathlib import Path

WHITE = (0.95047, 1.0, 1.08883)  # D65


class AnalysisNotFound(FileNotFoundError):
    """La carpeta no tiene el `palette.json` y el `cuts.json` de `studio motion analyze`."""


def lab(color: str) -> tuple[float, float, float]:
    """sRGB en hex a CIE Lab con blanco D65.

    >>> [round(v) for v in lab('#FFFFFF')]
    [100, 0, 0]
    """
    linear = []
    for i in (1, 3, 5):
        c = int(color[i : i + 2], 16) / 255
        linear.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    r, g, b = linear
    x = (0.4124 * r + 0.3576 * g + 0.1805 * b) / WHITE[0]
    y = (0.2126 * r + 0.7152 * g + 0.0722 * b) / WHITE[1]
    z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / WHITE[2]
    fx, fy, fz = (v ** (1 / 3) if v > 0.008856 else 7.787 * v + 16 / 116 for v in (x, y, z))
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def delta_e(a: str, b: str) -> float:
    """ΔE CIE76 entre dos colores en hex."""
    return math.dist(lab(a), lab(b))


def load(folder: Path) -> tuple[list[dict], list[dict]]:
    """Los colores y las escenas de una carpeta de `analyze`."""
    try:
        colors = json.loads((folder / 'palette.json').read_text(encoding='utf-8'))['colors']
        scenes = json.loads((folder / 'cuts.json').read_text(encoding='utf-8'))['scenes']
    except (OSError, ValueError, KeyError) as error:
        raise AnalysisNotFound(str(folder)) from error
    return colors, scenes


def compare(reference: Path, own: Path) -> dict:
    """Por cada color de la referencia, el más cercano de la propia; y la mediana de cuadros por escena de cada una."""
    ref_colors, ref_scenes = load(reference)
    own_colors, own_scenes = load(own)
    colors = []
    for color in ref_colors:
        nearest = min(own_colors, key=lambda other: delta_e(color['hex'], other['hex']))
        distance = round(delta_e(color['hex'], nearest['hex']), 2)
        colors.append({'ref': color['hex'], 'share': color['share'], 'own': nearest['hex'], 'delta_e': distance})
    ref_frames = statistics.median(scene['frames'] for scene in ref_scenes)
    own_frames = statistics.median(scene['frames'] for scene in own_scenes)
    scene = {'ref': ref_frames, 'own': own_frames, 'ratio': round(own_frames / ref_frames, 3) if ref_frames else None}
    return {'colors': colors, 'scene_frames': scene}
