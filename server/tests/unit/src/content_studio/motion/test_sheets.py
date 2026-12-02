"""Comandos de hojas de contacto y tiras (spec 049, AC-4)."""

from pathlib import Path

from content_studio.motion import sheets


def test_ac4_sheet_and_strip_commands(tmp_path):
    """AC-4: un video de 40 s da 3 hojas de 15 s y una tira de 12 cuadros que empieza 6 cuadros antes de cada corte."""
    contact = sheets.contact_commands(Path('ref.mp4'), 40.0, tmp_path)
    strips = sheets.strip_commands(Path('ref.mp4'), [{'t': 5.0, 'frame': 150}, {'t': 10.0, 'frame': 300}], 30, tmp_path)

    assert len(contact) == 3
    assert [command[command.index('-ss') + 1] for command in contact] == ['0', '15', '30']
    assert all(command[command.index('-t') + 1] == '15' for command in contact)
    assert contact[0][contact[0].index('-vf') + 1] == 'fps=2,scale=270:-1,tile=6x5'
    assert contact[2][-1] == str(tmp_path / 'contact-2.png')
    assert len(strips) == 2
    assert [command[command.index('-ss') + 1] for command in strips] == ['4.800', '9.800']
    assert strips[0][strips[0].index('-vf') + 1] == 'scale=360:-1,tile=6x2'
    assert strips[1][-1] == str(tmp_path / 'strip-1.png')
