"""Ficha a medio llenar (spec 049, D-3)."""

from content_studio.motion import style_card


def test_render_marks_what_to_measure_in_the_strips():
    cuts = {'scenes': [{'start': 0.0, 'end': 5.0, 'frames': 150}]}
    audio = {'events': [], 'per_minute': 0.0, 'bed_db': -70.0}

    colors = [{'hex': '#0E0E10', 'share': 1.0}]

    text = style_card.render('ref', 5.0, 30.0, colors, cuts, audio, {'strips': ['strip-0.png']})

    assert text.startswith('# ref: ficha de estilo')
    assert 'medir en strip-0.png' in text
    assert '0 eventos' in text
