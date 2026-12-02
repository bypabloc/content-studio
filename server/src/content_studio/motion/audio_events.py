"""Mapa de eventos de sonido con astats y aspectralstats de ffmpeg (spec 049): ventanas de 10 ms, sin numpy.

Un evento empieza cuando el RMS supera el fondo en 9 dB, termina cuando baja a menos de 3 dB sobre él, y se parte
si dentro llega otro ataque (un salto de 6 dB entre ventanas). Las clases salen de la guía (03-imitar-estilos §3.4).
"""

from __future__ import annotations

import math
import re
import statistics
from pathlib import Path

WINDOW = 0.01
FLOOR_DB = -120.0
MIN_BED_DB = -70.0  # la mediana de un video con silencio digital es -120: el fondo útil no baja de -70 dB
START_DB, END_DB, ATTACK_DB = 9.0, 3.0, 6.0
FIELDS = {
    'lavfi.astats.Overall.RMS_level': 1,
    'lavfi.aspectralstats.1.centroid': 2,
    'lavfi.aspectralstats.1.flatness': 3,
}
FRAME = re.compile(r'^frame:\s*\d+\s+pts:\s*\S+\s+pts_time:\s*([\d.]+)')


def command(video: Path | str) -> list[str]:
    """ffmpeg que imprime RMS, centroide y planitud de cada ventana de 10 ms (mono, 48 kHz)."""
    chain = (
        'aformat=channel_layouts=mono,aresample=48000,asetnsamples=n=480,astats=metadata=1:reset=1,'
        'aspectralstats=measure=centroid+flatness,ametadata=print:file=-'
    )
    return ['ffmpeg', '-v', 'error', '-i', str(video), '-vn', '-af', chain, '-f', 'null', '-']


def _number(text: str, missing: float) -> float:
    value = float(text)
    return missing if math.isnan(value) or math.isinf(value) else value


def windows(text: str) -> list[tuple[float, float, float, float]]:
    """`(t, rms_db, centroid, flatness)` por ventana; -inf queda en el piso de -120 dB y nan en 0."""
    rows: list[list[float]] = []
    for line in text.splitlines():
        if found := FRAME.match(line):
            rows.append([float(found[1]), FLOOR_DB, 0.0, 0.0])
        elif rows and '=' in line:
            key, value = line.strip().split('=', 1)
            if key in FIELDS:
                rows[-1][FIELDS[key]] = _number(value, FLOOR_DB if FIELDS[key] == 1 else 0.0)
    return [(t, rms, centroid, flatness) for t, rms, centroid, flatness in rows]


def _classify(dur: float, levels: list[float], centroid: float, flatness: float) -> str:
    half = len(levels) // 2
    rising = half > 0 and statistics.fmean(levels[half:]) - statistics.fmean(levels[:half]) >= 6
    if dur > 0.3 and rising and levels.index(max(levels)) >= len(levels) * 2 // 3:
        return 'riser'
    if dur > 0.18 and flatness > 0.08:
        return 'whoosh'
    if dur < 0.09 and centroid > 2500:
        return 'click'
    return 'pop' if dur < 0.2 else 'tonal'


def _event(rows: list[tuple[float, float, float, float]], end: float) -> dict:
    levels = [row[1] for row in rows]
    centroid = statistics.fmean(row[2] for row in rows)
    flatness = statistics.fmean(row[3] for row in rows)
    dur = round(end - rows[0][0], 3)
    return {
        't': round(rows[0][0], 3),
        'dur': dur,
        'centroid': round(centroid),
        'flatness': round(flatness, 3),
        'peak_db': round(max(levels), 1),
        'class': _classify(dur, levels, centroid, flatness),
    }


def bed(rows: list[tuple[float, float, float, float]]) -> float:
    """El fondo: la mediana del RMS, sin bajar de -70 dB."""
    return max(statistics.median(row[1] for row in rows), MIN_BED_DB) if rows else MIN_BED_DB


def detect(rows: list[tuple[float, float, float, float]]) -> list[dict]:
    """Los eventos sobre el fondo, con inicio, duración, centroide, planitud, pico y clase."""
    floor = bed(rows)
    events: list[dict] = []
    current: list[tuple[float, float, float, float]] = []
    for index, row in enumerate(rows):
        level = row[1]
        if current and (level < floor + END_DB or level - rows[index - 1][1] >= ATTACK_DB):
            events.append(_event(current, row[0]))
            current = []
        if not current and level > floor + START_DB:
            current = [row]
        elif current:
            current.append(row)
    if current:
        events.append(_event(current, current[-1][0] + WINDOW))
    return events


def summarize(rows: list[tuple[float, float, float, float]]) -> dict:
    """Lo que va a `audio-events.json`: los eventos, cuántos por minuto y el fondo."""
    events = detect(rows)
    minutes = (rows[-1][0] + WINDOW) / 60 if rows else 0
    return {'events': events, 'per_minute': round(len(events) / minutes, 1) if minutes else 0.0, 'bed_db': bed(rows)}
