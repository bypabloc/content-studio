"""Cortes de escena (spec 049): los secos con el filtro scene de ffmpeg y los que pasan por la pantalla vacía.

Un paneo o un fundido que deja el cuadro sin contenido no da un salto que `scene` vea (en el catálogo de violet-night
el puntaje máximo es 0,018): para esos, el corte es el primer cuadro vacío entre dos tramos con contenido.
"""

from __future__ import annotations

import re
from itertools import pairwise
from pathlib import Path

PTS = re.compile(r'Parsed_showinfo.*?\bpts_time:\s*([\d.]+)')


def command(video: Path | str, threshold: float = 0.3) -> list[str]:
    """ffmpeg que imprime con showinfo cada cuadro cuyo cambio de escena supera el umbral."""
    return ['ffmpeg', '-hide_banner', '-nostats', '-i', str(video), '-vf', f"select='gt(scene,{threshold})',showinfo"]


def parse(stderr: str, fps: float) -> list[dict]:
    """Los cortes de la salida de showinfo como `{'t', 'frame'}`."""
    return [{'t': round(float(t), 3), 'frame': round(float(t) * fps)} for t in PTS.findall(stderr)]


def scenes(cuts: list[dict], duration: float, fps: float) -> list[dict]:
    """Las escenas entre cortes, con inicio, fin y duración en cuadros."""
    bounds = [0.0, *(cut['t'] for cut in cuts), round(duration, 3)]
    return [
        {'start': start, 'end': end, 'frames': round(end * fps) - round(start * fps)}
        for start, end in pairwise(bounds)
        if end > start
    ]


GAP_SIZE = (108, 192)
GAP_LUMA = 48  # más claro que la bruma del fondo (luma ~40) y más oscuro que cualquier texto o tarjeta
MERGE_FRAMES = 2


def gap_command(video: Path | str, size: tuple[int, int] = GAP_SIZE) -> list[str]:
    """ffmpeg que escribe cada cuadro en gris, chico, por la salida estándar."""
    vf = f'scale={size[0]}:{size[1]},format=gray'
    return ['ffmpeg', '-v', 'error', '-i', str(video), '-vf', vf, '-f', 'rawvideo', 'pipe:1']


def gaps(data: bytes, fps: float, size: tuple[int, int] = GAP_SIZE, luma: int = GAP_LUMA) -> list[dict]:
    """Primer cuadro vacío de cada hueco que separa dos tramos con contenido."""
    table = bytes(1 if value > luma else 0 for value in range(256))
    n = size[0] * size[1]
    lit = [sum(data[i : i + n].translate(table)) > 0 for i in range(0, len(data) - n + 1, n)]
    later, seen = [False] * len(lit), False
    for i in range(len(lit) - 1, -1, -1):  # ¿queda contenido de aquí en adelante?
        seen = seen or lit[i]
        later[i] = seen
    return [{'t': round(i / fps, 3), 'frame': i} for i in range(1, len(lit)) if not lit[i] and lit[i - 1] and later[i]]


def merge(*found: list[dict]) -> list[dict]:
    """Une listas de cortes; dos a menos de 2 cuadros son el mismo y queda el primero."""
    out: list[dict] = []
    for cut in sorted((cut for cuts in found for cut in cuts), key=lambda cut: cut['frame']):
        if not out or cut['frame'] - out[-1]['frame'] > MERGE_FRAMES:
            out.append(cut)
    return out
