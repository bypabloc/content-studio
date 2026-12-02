"""Efectos de sonido de violet-night sintetizados con stdlib (spec 048, D-8): senos, ruido filtrado y envolventes.

Deterministas: el ruido usa una semilla fija por tipo, así dos corridas dan los mismos bytes. El repo no versiona audio;
`ensure` los escribe en la carpeta del motor y no reescribe los que ya están iguales.
"""

from __future__ import annotations

import array
import io
import math
import random
import wave
from collections.abc import Callable
from pathlib import Path

RATE = 48000
PEAK = 0.89  # -1,01 dBFS: el pico queda por debajo de -1 dBFS
EDGE = 0.004  # 4 ms de fundido final para que ningún efecto termine en un clic

Signal = list[float]


def _times(seconds: float) -> range:
    return range(round(seconds * RATE))


def _noise(seconds: float, seed: int) -> Signal:
    rng = random.Random(seed)
    return [rng.uniform(-1, 1) for _ in _times(seconds)]


def _lowpass(signal: Signal, cutoff: Callable[[float], float]) -> Signal:
    """Filtro de un polo con una frecuencia de corte que puede variar en el tiempo."""
    out, state = [], 0.0
    for index, sample in enumerate(signal):
        alpha = 1 - math.exp(-2 * math.pi * cutoff(index / len(signal)) / RATE)
        state += alpha * (sample - state)
        out.append(state)
    return out


def _highpass(signal: Signal, cutoff: float) -> Signal:
    return [sample - low for sample, low in zip(signal, _lowpass(signal, lambda _: cutoff), strict=True)]


def _sweep(seconds: float, start: float, end: float, curve: float = 1.0) -> Signal:
    """Seno que va de `start` a `end` Hz; la fase se acumula para que no haya saltos."""
    out, phase, count = [], 0.0, len(_times(seconds))
    for index in range(count):
        frequency = start + (end - start) * (index / max(count - 1, 1)) ** curve
        phase += 2 * math.pi * frequency / RATE
        out.append(math.sin(phase))
    return out


def _envelope(signal: Signal, attack: float, decay: float | None = None, swell: float = 0.0) -> Signal:
    """Ataque lineal, caída exponencial (`decay` en segundos) o subida `swell` (fracción de la duración)."""
    count, out = len(signal), []
    for index, sample in enumerate(signal):
        t = index / RATE
        gain = min(1.0, t / attack) if attack else 1.0
        if swell:
            position = index / count
            gain *= (position / swell) ** 2 if position < swell else max(0.0, 1 - (position - swell) / (1 - swell))
        if decay:
            gain *= math.exp(-t / decay)
        out.append(sample * gain)
    return out


def _mix(*signals: tuple[float, Signal]) -> Signal:
    length = max(len(signal) for _, signal in signals)
    return [sum(gain * signal[i] for gain, signal in signals if i < len(signal)) for i in range(length)]


def _pan() -> Signal:
    noise = _lowpass(_noise(0.45, 1), lambda p: 300 + 2700 * math.sin(math.pi * p))
    return _envelope(noise, 0.01, swell=0.55)


def _land() -> Signal:
    body = _sweep(0.35, 90, 42, 0.5)
    thump = _lowpass(_noise(0.35, 2), lambda _: 400)
    return _envelope(_mix((1.0, body), (0.6, thump)), 0.003, decay=0.08)


def _reveal() -> Signal:
    air = _lowpass(_noise(0.6, 3), lambda p: 600 + 3000 * p)
    return _envelope(_mix((1.0, air), (0.25, _sweep(0.6, 400, 1200))), 0.0, swell=0.9)


def _pop() -> Signal:
    return _envelope(_sweep(0.09, 520, 1150, 0.6), 0.002, decay=0.025)


def _type() -> Signal:
    return _envelope(_highpass(_noise(0.025, 5), 2500), 0.0015, decay=0.005)


def _click() -> Signal:
    return _envelope(_mix((0.7, _sweep(0.04, 2400, 2000)), (0.5, _highpass(_noise(0.04, 6), 3000))), 0.001, decay=0.008)


def _rise() -> Signal:
    tone = _sweep(0.8, 220, 880, 2.0)
    air = _lowpass(_noise(0.8, 7), lambda p: 500 + 2500 * p)
    return _envelope(_mix((0.6, tone), (0.5, air)), 0.0, swell=0.85)


def _count() -> Signal:
    return _envelope(_mix((0.8, _sweep(0.02, 1800, 1800)), (0.3, _highpass(_noise(0.02, 8), 3000))), 0.001, decay=0.004)


def _chime() -> Signal:
    tones = _mix((0.6, _sweep(1.4, 880, 880)), (0.35, _sweep(1.4, 1320, 1320)), (0.15, _sweep(1.4, 1760, 1760)))
    return _envelope(tones, 0.004, decay=0.35)


def _page() -> Signal:
    noise = _noise(0.3, 9)
    high, low = _lowpass(noise, lambda _: 3200), _lowpass(noise, lambda _: 500)
    band = [a - b for a, b in zip(high, low, strict=True)]
    return _envelope(band, 0.0, swell=0.35)


def _switch() -> Signal:
    tick = _envelope(_highpass(_noise(0.02, 10), 2000), 0.001, decay=0.004)
    gap = [0.0] * round(0.025 * RATE)
    return tick + gap + [0.6 * sample for sample in tick]


KINDS: dict[str, Callable[[], Signal]] = {
    'pan': _pan,
    'land': _land,
    'reveal': _reveal,
    'pop': _pop,
    'type': _type,
    'click': _click,
    'rise': _rise,
    'count': _count,
    'chime': _chime,
    'page': _page,
    'switch': _switch,
}


def _encode(signal: Signal) -> bytes:
    """Fundido final, normalización a -1 dBFS y WAV mono de 16 bits."""
    fade = min(round(EDGE * RATE), len(signal))
    shaped = [sample * min(1.0, (len(signal) - 1 - index) / fade) for index, sample in enumerate(signal)]
    peak = max(abs(sample) for sample in shaped) or 1.0
    samples = array.array('h', (round(sample / peak * PEAK * 32767) for sample in shaped))
    buffer = io.BytesIO()
    with wave.open(buffer, 'wb') as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(RATE)
        handle.writeframes(samples.tobytes())
    return buffer.getvalue()


def ensure(folder: Path) -> list[Path]:
    """Deja los once WAV del mapa en `folder`; los que ya tienen el mismo contenido no se tocan."""
    folder.mkdir(parents=True, exist_ok=True)
    written = []
    for kind, synth in KINDS.items():
        target = folder / f'{kind}.wav'
        data = _encode(synth())
        if not target.is_file() or target.read_bytes() != data:
            target.write_bytes(data)
        written.append(target)
    return written
