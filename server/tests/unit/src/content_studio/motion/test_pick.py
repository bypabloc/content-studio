"""Colores exactos con ffmpeg real (spec 049, AC-6)."""

import subprocess

import pytest

from content_studio.motion import pick


@pytest.fixture
def video(tmp_path):
    path = tmp_path / 'violeta.mp4'
    subprocess.run(
        ['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=c=#8985CB:s=64x64:r=4:d=1,format=rgb24']
        + ['-c:v', 'libx264rgb', '-crf', '0', str(path)],
        check=True,
    )
    return path


def test_ac6_pick_pixels(video):
    """AC-6: dos puntos dan su hex; uno fuera del cuadro es pick_out_of_frame."""
    found = pick.pick(video, 0.5, [(5, 5), (60, 30)])

    assert [(item['x'], item['y'], item['hex']) for item in found] == [(5, 5, '#8985CB'), (60, 30, '#8985CB')]
    with pytest.raises(pick.OutOfFrame) as error:
        pick.pick(video, 0.5, [(64, 10)])
    assert error.value.params == {'x': 64, 'y': 10, 'width': 64, 'height': 64}
