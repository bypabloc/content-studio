"""Subtítulos y beats anclados a las palabras de words.json (spec 050, AC-1 y AC-2)."""

import pytest

from content_studio.motion import track

TEXT = [
    (' Así', 0.40, 0.62),
    (' se', 0.62, 0.75),
    (' hace', 0.75, 1.00),
    (' motion,', 1.00, 1.50),
    (' con', 1.80, 1.95),
    (' código', 1.95, 2.40),
    (' y', 2.40, 2.50),
    (' Remotion.', 2.50, 3.10),
    (' Todo', 3.50, 3.80),
    (' medido', 3.80, 4.30),
]
WORDS = [{'word': w, 'start': s, 'end': e, 'probability': 0.9} for w, s, e in TEXT]
PAYLOAD = {
    'duration': 4.5,
    'segments': [{'start': 0.4, 'end': 3.1, 'words': WORDS[:8]}, {'start': 3.5, 'end': 4.3, 'words': WORDS[8:]}],
}


def test_ac1_caption_chunks():
    """AC-1: hasta 3 palabras, 28 caracteres o 1,2 s, corte tras puntuación, palabra clave entre asteriscos."""
    words = track.words(PAYLOAD)
    chunks = track.captions(words, fps=30, keywords=['remotion'])

    expected = ['Así se hace', 'motion,', 'con código y', '*Remotion*.', 'Todo medido']
    assert [chunk['text'] for chunk in chunks] == expected
    assert chunks[0] == {'at': 12, 'until': 30, 'text': 'Así se hace'}
    assert chunks[3]['at'] == 75
    for chunk, following in zip(chunks, chunks[1:], strict=False):
        assert chunk['until'] <= following['at']
    for chunk in chunks:
        assert len(chunk['text'].replace('*', '')) <= 28


def test_long_words_split_by_characters_and_time():
    words = [
        {'word': 'supercalifragilistico', 'start': 0.0, 'end': 0.5},
        {'word': 'espialidoso', 'start': 0.5, 'end': 1.0},
    ]

    assert [chunk['text'] for chunk in track.captions(words, fps=30, keywords=[])] == [
        'supercalifragilistico',
        'espialidoso',
    ]


def test_ac2_beats_on_words():
    """AC-2: por índice o por texto (sin mayúsculas ni tildes); until es el at del siguiente o el final."""
    words = track.words(PAYLOAD)
    beats = [
        {'text': 'Motión', 'component': 'Headline', 'props': {'text': 'Del audio al _video_'}},
        {'word': 8, 'component': 'Stamp', 'props': {'text': 'Listo'}},
    ]

    found = track.beats(words, beats, fps=30, end_frame=180)

    assert found == [
        {'at': 30, 'until': 105, 'component': 'Headline', 'props': {'text': 'Del audio al _video_'}},
        {'at': 105, 'until': 180, 'component': 'Stamp', 'props': {'text': 'Listo'}},
    ]


def test_ac2_beat_text_missing():
    """AC-2: un texto que no aparece en la narración es beat_word_not_found."""
    with pytest.raises(track.BeatWordNotFound) as error:
        track.beats(track.words(PAYLOAD), [{'text': 'nada', 'component': 'Stamp', 'props': {}}], fps=30, end_frame=99)

    assert error.value.text == 'nada'


def test_normal_drops_case_accents_and_punctuation():
    assert track.normal(' Motión,') == 'motion'


def test_no_beats_is_an_empty_list():
    assert track.beats(track.words(PAYLOAD), [], fps=30, end_frame=99) == []
