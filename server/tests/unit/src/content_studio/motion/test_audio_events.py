"""Eventos de sonido con astats y aspectralstats (spec 049, AC-3)."""

import pytest

from content_studio.motion import audio_events

BED = -50.0


def _windows():
    """Ventanas de 10 ms: un clic, un pop, un whoosh, un riser y un tono sobre un fondo de -50 dB."""
    plan = [
        (0.50, 0.03, lambda i, n: -12.0, 5200.0, 0.30),  # click
        (1.00, 0.12, lambda i, n: -14.0, 900.0, 0.02),  # pop
        (2.00, 0.40, lambda i, n: -18.0, 1500.0, 0.25),  # whoosh
        (3.00, 0.60, lambda i, n: -40.0 + 30.0 * i / n, 2500.0, 0.05),  # riser
        (4.50, 0.50, lambda i, n: -16.0, 880.0, 0.01),  # tonal
    ]
    out = []
    for index in range(600):
        t = round(index * 0.01, 2)
        level, centroid, flatness = BED, 300.0, 0.5
        for start, duration, curve, c, f in plan:
            if start <= t < start + duration - 1e-9:
                n = round(duration / 0.01)
                level, centroid, flatness = curve(round((t - start) / 0.01), n), c, f
        out.append((t, level, centroid, flatness))
    return out


def test_ac3_events_and_classes():
    """AC-3: cada evento con inicio y duración ±10 ms y su clase."""
    events = audio_events.detect(_windows())

    assert [event['class'] for event in events] == ['click', 'pop', 'whoosh', 'riser', 'tonal']
    for event, (start, duration) in zip(
        events, [(0.5, 0.03), (1.0, 0.12), (2.0, 0.4), (3.0, 0.6), (4.5, 0.5)], strict=True
    ):
        assert event['t'] == pytest.approx(start, abs=0.011)
        assert event['dur'] == pytest.approx(duration, abs=0.011)


METADATA = """frame:0    pts:0       pts_time:0
lavfi.astats.Overall.RMS_level=-inf
lavfi.aspectralstats.1.centroid=nan
lavfi.aspectralstats.1.flatness=nan
frame:1    pts:480     pts_time:0.01
lavfi.astats.Overall.RMS_level=-20.5
lavfi.aspectralstats.1.centroid=4100.25
lavfi.aspectralstats.1.flatness=0.12
"""


def test_ac3_parse_ametadata():
    """AC-3: las ventanas salen del texto de ametadata; -inf y nan quedan en el piso y en cero."""
    assert audio_events.windows(METADATA) == [(0.0, -120.0, 0.0, 0.0), (0.01, -20.5, 4100.25, 0.12)]


def test_summary_counts_per_minute_and_bed():
    summary = audio_events.summarize(_windows())

    assert len(summary['events']) == 5
    assert summary['per_minute'] == pytest.approx(50.0)
    assert summary['bed_db'] == BED
