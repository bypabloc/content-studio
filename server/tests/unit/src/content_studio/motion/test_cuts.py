"""Cortes de escena con select=scene y showinfo (spec 049, AC-2)."""

from content_studio.motion import cuts

SHOWINFO = """[Parsed_showinfo_1 @ 000001] config in time_base: 1/15360, frame_rate: 30/1
[Parsed_showinfo_1 @ 000001] n:   0 pts:  76800 pts_time:5       duration:    512 duration_time:0.0333333 fmt:yuv420p
[Parsed_showinfo_1 @ 000001] n:   1 pts: 153600 pts_time:10      duration:    512 duration_time:0.0333333 fmt:yuv420p
[Parsed_showinfo_1 @ 000001] n:   2 pts: 230912 pts_time:15.0333 duration:    512 duration_time:0.0333333 fmt:yuv420p
"""


def test_ac2_parse_scene_cuts():
    """AC-2: cortes en segundos y cuadros, y escenas con inicio, fin y duración."""
    found = cuts.parse(SHOWINFO, fps=30)

    assert found == [{'t': 5.0, 'frame': 150}, {'t': 10.0, 'frame': 300}, {'t': 15.033, 'frame': 451}]
    assert cuts.scenes(found, duration=20.0, fps=30) == [
        {'start': 0.0, 'end': 5.0, 'frames': 150},
        {'start': 5.0, 'end': 10.0, 'frames': 150},
        {'start': 10.0, 'end': 15.033, 'frames': 151},
        {'start': 15.033, 'end': 20.0, 'frames': 149},
    ]


def test_command_uses_the_threshold():
    command = cuts.command('ref.mp4', 0.25)

    assert command[command.index('-vf') + 1] == "select='gt(scene,0.25)',showinfo"


def _frames(*fractions, size=(10, 10)):
    """Cuadros en gris: cada uno con esa fracción de píxeles claros (200) sobre un fondo oscuro (14)."""
    n = size[0] * size[1]
    return b''.join(bytes([200] * round(f * n) + [14] * (n - round(f * n))) for f in fractions)


def test_gaps_mark_the_first_empty_frame_between_two_scenes():
    """Un paneo que pasa por la pantalla vacía es un corte en su primer cuadro vacío; el inicio y el final no."""
    data = _frames(0, 0, 0.2, 0.3, 0.1, 0, 0, 0.4, 0.5, 0, 0, size=(10, 10))

    assert cuts.gaps(data, fps=30, size=(10, 10)) == [{'t': 0.167, 'frame': 5}]


def test_merge_keeps_one_cut_per_moment():
    found = cuts.merge([{'t': 5.0, 'frame': 150}], [{'t': 5.033, 'frame': 151}, {'t': 10.0, 'frame': 300}])

    assert found == [{'t': 5.0, 'frame': 150}, {'t': 10.0, 'frame': 300}]
