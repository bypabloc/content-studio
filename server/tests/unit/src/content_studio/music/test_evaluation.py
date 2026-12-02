"""Red de voz de la música (spec 053, D-1 y D-4): medir, regenerar, quitar la voz y volver a medir, sin GPU."""

from __future__ import annotations

from pathlib import Path

from content_studio.music import evaluation


class Track:
    """Las pistas de un trabajo falso: cuáles cantan, y qué hacen regenerar y quitar la voz."""

    def __init__(self, tmp_path: Path, names: list[str], singing: set[str], fixed_by: str | None = None) -> None:
        self.paths = [tmp_path / f'{name}.wav' for name in names]
        for path in self.paths:
            path.write_bytes(b'RIFF')
        self.singing = {tmp_path / f'{name}.wav' for name in singing}
        self.fixed_by = fixed_by  # 'regenerate', 'strip' o None (nada la arregla)
        self.calls: list[tuple[str, list[str]]] = []

    def measure(self, paths: list[Path]) -> list[Path]:
        self.calls.append(('measure', [p.stem for p in paths]))
        return [p for p in paths if p in self.singing or not p.exists()]

    def _act(self, name: str, paths: list[Path]) -> None:
        self.calls.append((name, [p.stem for p in paths]))
        if self.fixed_by == name:
            self.singing -= set(paths)

    def regenerate(self, paths: list[Path]) -> None:
        self._act('regenerate', paths)

    def strip(self, paths: list[Path]) -> None:
        self._act('strip', paths)

    def guard(self, retries: int) -> tuple[list[Path], list[Path]]:
        return evaluation.guard(self.paths, self.regenerate, retries, self.measure, self.strip)


def test_ac2_a_clean_track_is_measured_once_and_nothing_is_removed(tmp_path):
    tracks = Track(tmp_path, ['a', 'b'], singing=set())

    assert tracks.guard(retries=2) == ([], [])
    assert tracks.calls == [('measure', ['a', 'b'])]


def test_ac2_a_track_that_is_clean_after_regenerating_keeps_its_voice_free_mix(tmp_path):
    tracks = Track(tmp_path, ['a', 'b'], singing={'b'}, fixed_by='regenerate')

    assert tracks.guard(retries=2) == ([], [])
    assert ('regenerate', ['b']) in tracks.calls
    assert not any(name == 'strip' for name, _ in tracks.calls)


def test_ac1_a_track_that_still_sings_is_replaced_by_its_stem_without_voice(tmp_path):
    tracks = Track(tmp_path, ['a', 'b'], singing={'a'}, fixed_by='strip')

    pending, removed = tracks.guard(retries=1)

    assert pending == [] and removed == [tmp_path / 'a.wav']
    assert tracks.calls == [
        ('measure', ['a', 'b']),
        ('regenerate', ['a']),
        ('measure', ['a']),
        ('strip', ['a']),
        ('measure', ['a']),
    ]


def test_ac2_a_track_that_sings_even_without_the_stem_is_still_pending(tmp_path):
    tracks = Track(tmp_path, ['a'], singing={'a'})

    assert tracks.guard(retries=0) == ([tmp_path / 'a.wav'], [])


def test_ac2_a_missing_track_is_not_stripped_and_stays_pending(tmp_path):
    tracks = Track(tmp_path, ['a'], singing=set(), fixed_by='strip')
    tracks.paths[0].unlink()

    pending, removed = tracks.guard(retries=0)

    assert pending == [tmp_path / 'a.wav'] and removed == []
    assert ('strip', []) in tracks.calls or not any(name == 'strip' for name, _ in tracks.calls)
