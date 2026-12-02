"""Tramos sugeridos para importar una voz desde audio libre (spec 047, AC-4)."""

from __future__ import annotations

from content_studio.narration import span_suggest


def words(*items, speaker=None):
    """Palabras de un segmento: (inicio, fin, texto)."""
    return [
        {'start': s, 'end': e, 'word': w, 'probability': 0.9, **({'speaker': speaker} if speaker else {})}
        for s, e, w in items
    ]


def steady(start, end, step=0.5, speaker=None, last='fin.'):
    """Habla continua de `start` a `end`: una palabra cada `step` s con 0,1 s de aire entre palabras."""
    items, t = [], start
    while t + step <= end + 1e-9:
        items.append((round(t, 3), round(t + step - 0.1, 3), 'palabra'))
        t += step
    items[-1] = (items[-1][0], items[-1][1], last)
    return words(*items, speaker=speaker)


def payload(*segments):
    return {'segments': [{'words': ws} for ws in segments]}


def test_ac4_a_span_lasts_8_to_12_seconds_with_its_edges_and_cuts_between_words():
    spans = span_suggest.suggest(payload(steady(1.0, 11.0)))

    assert spans
    for span in spans:
        assert 8.0 <= span['end'] - span['start'] <= 12.0
    first = spans[0]
    assert first['start'] == 0.7  # 0,3 s antes de la primera palabra
    assert first['text'].startswith('palabra') and first['text'].endswith('fin.')


def test_ac4_a_pause_longer_than_a_second_splits_the_speech():
    talk = payload(steady(0.5, 6.5, last='uno.'), steady(8.0, 14.0, last='dos.'))  # 1,6 s de pausa en el medio

    spans = span_suggest.suggest(talk)

    assert all(not (span['start'] < 7.0 < span['end']) for span in spans)


def test_ac4_two_speakers_in_one_span_are_discarded():
    talk = payload(steady(0.5, 5.5, speaker='A', last='hola.'), steady(5.6, 11.0, speaker='B', last='chau.'))

    assert span_suggest.suggest(talk) == []


def test_ac4_spans_do_not_overlap_and_are_at_most_three_by_score():
    long_talk = payload(*[steady(0.5 + k * 10.5, 10.0 + k * 10.5) for k in range(6)])  # seis frases con aire

    spans = span_suggest.suggest(long_talk)

    assert len(spans) == 3
    assert [s['score'] for s in spans] == sorted((s['score'] for s in spans), reverse=True)
    ordered = sorted(spans, key=lambda s: s['start'])
    assert all(a['end'] <= b['start'] for a, b in zip(ordered, ordered[1:], strict=False))


def test_ac4_short_speech_gives_no_span():
    assert span_suggest.suggest(payload(steady(0.5, 4.0))) == []
    assert span_suggest.suggest({'segments': []}) == []
