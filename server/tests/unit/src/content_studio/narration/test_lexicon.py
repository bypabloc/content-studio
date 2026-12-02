"""Léxico de pronunciación (spec 054): cómo se lee cada palabra, aplicado antes del motor."""

from __future__ import annotations

from types import SimpleNamespace

import numpy as np
import soundfile as sf

from content_studio.narration import lexicon
from content_studio.narration.blocks import prepare_blocks
from content_studio.narration.text.segments import segments

SQL = {'SQL': 'ese cu ele'}


def test_ac1_a_whole_word_is_replaced_whatever_its_case():
    assert lexicon.apply('Usa SQL y sql.', SQL) == 'Usa ese cu ele y ese cu ele.'


def test_ac1_part_of_another_word_does_not_change():
    assert lexicon.apply('Usa SQLite.', SQL) == 'Usa SQLite.'


def test_ac1_script_marks_do_not_change():
    text = '[estilo: sql] Hola SQL [pausa: 1]'

    assert lexicon.apply(text, {'sql': 'X', 'pausa': 'Y'}) == '[estilo: sql] Hola X [pausa: 1]'


def test_ac1_the_longest_entry_wins():
    entries = {'Visual': 'visual', 'Visual Studio Code': 'visual estudio code'}

    assert lexicon.apply('Abre Visual Studio Code.', entries) == 'Abre visual estudio code.'


def test_ac1_an_empty_lexicon_leaves_the_text_as_is():
    assert lexicon.apply('Usa SQL.', {}) == 'Usa SQL.'
    assert lexicon.apply('Usa SQL.', {' ': 'x', '': 'y'}) == 'Usa SQL.'


def test_ac3_segments_keep_text_and_spoken():
    secs = lexicon.speak(segments('Usa SQL.', 'expert'), SQL)

    assert secs[0]['text'] == 'Usa SQL.'
    assert secs[0]['spoken'] == 'Usa ese cu ele.'


def test_ac3_the_engine_gets_the_spoken_text(tmp_path):
    sf.write(tmp_path / 'expert.wav', np.zeros(48000 * 10, dtype=np.float32), 48000)
    (tmp_path / 'expert.txt').write_text('texto de la referencia', encoding='utf-8')
    spec = SimpleNamespace(name='qwen-1.7b', ref_max_s=15, txt='optional')
    engine = SimpleNamespace(spec=spec, mode=lambda txt: 'clone', emotion=lambda *args: None, intensity=False)
    secs = lexicon.speak(segments('Usa SQL.', 'expert'), SQL)

    block = prepare_blocks(engine, secs, tmp_path)[0]

    assert 'ese cu ele' in block['send']
    assert block['text'] == 'Usa SQL.'
