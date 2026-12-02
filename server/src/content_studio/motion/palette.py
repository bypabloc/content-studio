"""Paleta dominante de un video por k-means, con stdlib (spec 049, D-1).

ffmpeg baja el video a 96×170 a 1 cuadro por segundo tomando píxeles reales (vecino más cercano); el k-means corre
sobre los colores únicos con su peso, así un video de un minuto son unas decenas de miles de puntos.
"""

from __future__ import annotations

import random
import subprocess
from collections import Counter
from pathlib import Path

Pixel = tuple[int, int, int]
MIN_SHARE = 0.005  # un color con menos del 0,5 % de los píxeles no entra en la paleta


def sample_command(video: Path | str, fps: int = 1, size: tuple[int, int] = (96, 170)) -> list[str]:
    """ffmpeg que escribe los cuadros en RGB de 24 bits por la salida estándar."""
    width, height = size
    vf = f'fps={fps},scale={width}:{height}:flags=neighbor'  # sin mezclar el texto con el fondo: colores reales
    return ['ffmpeg', '-v', 'error', '-i', str(video), '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', 'pipe:1']


def sample(video: Path | str, fps: int = 1, size: tuple[int, int] = (96, 170)) -> list[Pixel]:
    """Los píxeles de los cuadros muestreados."""
    data = subprocess.run(sample_command(video, fps, size), capture_output=True, check=True).stdout
    return [(data[i], data[i + 1], data[i + 2]) for i in range(0, len(data) - 2, 3)]


def _distance(a: tuple[float, ...], b: tuple[float, ...]) -> float:
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2


def _nearest(point: Pixel, centers: list[tuple[float, ...]]) -> int:
    distances = [_distance(point, center) for center in centers]
    return distances.index(min(distances))


def _seeds(points: list[Pixel], weights: list[int], k: int, rng: random.Random) -> list[tuple[float, ...]]:
    """Inicialización k-means++: cada centro nuevo, lejos de los anteriores (peso por distancia al cuadrado)."""
    centers: list[tuple[float, ...]] = [tuple(map(float, rng.choices(points, weights)[0]))]
    while len(centers) < k:
        far = [w * min(_distance(p, c) for c in centers) for p, w in zip(points, weights, strict=True)]
        if not any(far):
            break
        centers.append(tuple(map(float, rng.choices(points, far)[0])))
    return centers


def kmeans(pixels: list[Pixel], k: int = 8, seed: int = 0, iters: int = 12) -> list[dict]:
    """Colores dominantes como `{'hex', 'share'}`, de mayor a menor participación.

    >>> kmeans([(255, 0, 0)] * 4)
    [{'hex': '#FF0000', 'share': 1.0}]
    """
    counts = Counter(pixels)
    points, weights = list(counts), list(counts.values())
    rng = random.Random(seed)
    centers = _seeds(points, weights, min(k, len(points)), rng)
    labels = [0] * len(points)
    for _ in range(iters):
        labels = [_nearest(point, centers) for point in points]
        sums = [[0.0, 0.0, 0.0, 0] for _ in centers]
        for point, weight, label in zip(points, weights, labels, strict=True):
            total = sums[label]
            for channel in range(3):
                total[channel] += point[channel] * weight
            total[3] += weight
        centers = [(s[0] / s[3], s[1] / s[3], s[2] / s[3]) if s[3] else c for s, c in zip(sums, centers, strict=True)]
    size = sum(weights)
    shares = [0] * len(centers)
    for weight, label in zip(weights, labels, strict=True):
        shares[label] += weight
    colors = [
        {'hex': '#{:02X}{:02X}{:02X}'.format(*(round(v) for v in center)), 'share': round(share / size, 4)}
        for center, share in zip(centers, shares, strict=True)
        if share / size >= MIN_SHARE
    ]
    return sorted(colors, key=lambda color: -color['share'])
