"""Tramos sugeridos para importar una voz desde audio libre (spec 047, D-3 y AC-4). Solo stdlib.

Sobre el `words.json` de un trabajo `transcribe`: ventanas de habla continua de 8 a 12 s (con los bordes de silencio que
pide el chequeo), que empiezan y terminan entre palabras, sin pausas largas y con un solo hablante.
"""

from __future__ import annotations

from content_studio.narration.profile_takes import IMPORT_SPAN

LEAD, TRAIL = 0.3, 0.4  # s de aire antes y después del habla: el chequeo pide de 0,2 a 0,6 en cada borde
GAP = 0.25  # s de silencio entre palabras que permite abrir o cerrar un tramo
PAUSE_MAX = 1.0  # s: una pausa interna más larga parte el habla (la misma regla que voice_check)
ENDINGS = ('.', '?', '!')


def _words(payload: dict) -> list[dict]:
    """Las palabras de todos los segmentos, ordenadas por inicio y sin espacios."""
    found = [dict(w, word=str(w['word']).strip()) for seg in payload.get('segments', []) for w in seg.get('words', [])]
    return sorted(found, key=lambda w: w['start'])


def _opens(words: list[dict], i: int) -> bool:
    """¿La palabra `i` puede abrir un tramo? Al principio, tras un silencio o tras el final de una frase."""
    return i == 0 or words[i]['start'] - words[i - 1]['end'] >= GAP or words[i - 1]['word'].endswith(ENDINGS)


def _closes(words: list[dict], j: int) -> bool:
    """¿La palabra `j` puede cerrar un tramo? Al final, antes de un silencio o al terminar una frase."""
    return j == len(words) - 1 or words[j + 1]['start'] - words[j]['end'] >= GAP or words[j]['word'].endswith(ENDINGS)


def _candidate(words: list[dict], i: int, low: float, high: float) -> dict | None:
    """El tramo más largo que abre en `i`, cierra entre palabras y dura de `low` a `high` s; None si no hay."""
    start = max(0.0, words[i]['start'] - LEAD)
    best = None
    for j in range(i, len(words)):
        if j > i and words[j]['start'] - words[j - 1]['end'] > PAUSE_MAX:
            break
        if words[j]['end'] + TRAIL - start > high:
            break
        if _closes(words, j) and words[j]['end'] + TRAIL - start >= low:
            best = j
    if best is None:
        return None
    span = words[i : best + 1]
    if len({w.get('speaker') for w in span}) > 1:
        return None
    end = span[-1]['end'] + TRAIL
    speech = sum(w['end'] - w['start'] for w in span)
    probability = sum(w.get('probability', 1.0) for w in span) / len(span)
    text = ' '.join(w['word'] for w in span)
    score = round(speech / (end - start) * probability, 3)
    return {'start': round(start, 2), 'end': round(end, 2), 'text': text, 'score': score}


def suggest(payload: dict, low: float = IMPORT_SPAN[0], high: float = IMPORT_SPAN[1], limit: int = 3) -> list[dict]:
    """Hasta `limit` tramos sin solaparse, de mayor a menor puntaje (fracción con habla × probabilidad media).

    >>> suggest({'segments': []})
    []
    """
    words = _words(payload)
    found = [_candidate(words, i, low, high) for i in range(len(words)) if _opens(words, i)]
    chosen: list[dict] = []
    for span in sorted((c for c in found if c), key=lambda c: -c['score']):
        if all(span['end'] <= other['start'] or span['start'] >= other['end'] for other in chosen):
            chosen.append(span)
        if len(chosen) == limit:
            break
    return chosen
