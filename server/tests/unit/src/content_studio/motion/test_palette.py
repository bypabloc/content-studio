"""Paleta por k-means con stdlib (spec 049, AC-1)."""

from content_studio.motion import palette


def test_ac1_kmeans_palette():
    """AC-1: tres colores puros en 60/30/10 salen ordenados por participación, deterministas."""
    pixels = [(14, 14, 16)] * 600 + [(137, 133, 203)] * 300 + [(230, 229, 234)] * 100

    first = palette.kmeans(pixels, k=8, seed=0)
    second = palette.kmeans(pixels, k=8, seed=0)

    assert first == second
    assert [color['hex'] for color in first] == ['#0E0E10', '#8985CB', '#E6E5EA']
    assert [abs(color['share'] - share) <= 0.01 for color, share in zip(first, (0.6, 0.3, 0.1), strict=True)] == [
        True,
        True,
        True,
    ]


def test_tiny_clusters_are_dropped():
    pixels = [(0, 0, 0)] * 999 + [(255, 255, 255)]

    assert [color['hex'] for color in palette.kmeans(pixels, k=2)] == ['#000000']


def test_sample_command_reads_rgb24_frames():
    command = palette.sample_command('ref.mp4', fps=1, size=(96, 170))

    assert command[command.index('-vf') + 1] == 'fps=1,scale=96:170:flags=neighbor'
    assert command[-3:] == ['-pix_fmt', 'rgb24', 'pipe:1']
