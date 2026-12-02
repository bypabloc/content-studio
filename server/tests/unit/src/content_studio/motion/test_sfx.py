"""Efectos de sonido de violet-night sintetizados con stdlib (spec 048, AC-6)."""

import array
import math
import wave

from content_studio.motion import sfx


def _peak_dbfs(path):
    with wave.open(str(path), 'rb') as handle:
        samples = array.array('h', handle.readframes(handle.getnframes()))
    return 20 * math.log10(max(abs(sample) for sample in samples) / 32768)


def test_ac6_sfx_files(tmp_path):
    """AC-6: once WAV mono de 16 bits a 48 kHz, iguales entre corridas, de 15 ms a 2,5 s y con pico ≤ -1 dBFS."""
    first = sfx.ensure(tmp_path / 'a')
    second = sfx.ensure(tmp_path / 'b')

    assert [path.stem for path in first] == list(sfx.KINDS)
    assert len(first) == 11
    for one, other in zip(first, second, strict=True):
        assert one.read_bytes() == other.read_bytes()
        with wave.open(str(one), 'rb') as handle:
            assert (handle.getnchannels(), handle.getsampwidth(), handle.getframerate()) == (1, 2, 48000)
            duration = handle.getnframes() / handle.getframerate()
        assert 0.015 <= duration <= 2.5, one.name
        assert _peak_dbfs(one) <= -1, one.name


def test_ac6_sfx_not_rewritten(tmp_path):
    """AC-6: si ya existen con el mismo contenido, no se reescriben."""
    paths = sfx.ensure(tmp_path)
    before = {path: path.stat().st_mtime_ns for path in paths}

    sfx.ensure(tmp_path)

    assert {path: path.stat().st_mtime_ns for path in paths} == before


def test_edges_start_and_end_near_silence(tmp_path):
    """Sin clic: el primer y el último cuadro de cada efecto están casi en silencio."""
    for path in sfx.ensure(tmp_path):
        with wave.open(str(path), 'rb') as handle:
            samples = array.array('h', handle.readframes(handle.getnframes()))
        assert abs(samples[0]) < 200 and abs(samples[-1]) < 200, path.name
