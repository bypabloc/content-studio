"""Subtítulos y beats de motion desde el words.json de la transcripción (spec 050, D-1).

La composición solo dibuja: aquí se decide qué fragmento se ve en cada cuadro y en qué cuadro entra cada beat.
"""

from __future__ import annotations

import string
import unicodedata

MAX_WORDS, MAX_CHARS, MAX_SECONDS = 3, 28, 1.2
BREAK_AFTER = tuple('.,;:?!')


class BeatWordNotFound(ValueError):
    """El texto de un beat no aparece en la narración (`beat_word_not_found`)."""

    def __init__(self, text: str) -> None:
        """Guarda el texto que no se encontró."""
        super().__init__(text)
        self.text = text


def words(payload: dict) -> list[dict]:
    """Las palabras de todos los segmentos, en orden, con el texto sin espacios alrededor."""
    return [
        {'word': item['word'].strip(), 'start': float(item['start']), 'end': float(item['end'])}
        for segment in payload.get('segments', [])
        for item in segment.get('words', [])
        if item['word'].strip()
    ]


def normal(text: str) -> str:
    """Minúsculas, sin tildes ni puntuación alrededor, para comparar palabras.

    >>> normal(' Canción!')
    'cancion'
    """
    plain = ''.join(c for c in unicodedata.normalize('NFD', text) if not unicodedata.combining(c))
    return plain.strip().strip(string.punctuation + '¿¡«»').lower()


def _mark(word: str, keywords: set[str]) -> str:
    """`*palabra*` si es clave, con la puntuación final fuera de los asteriscos."""
    if normal(word) not in keywords:
        return word
    core = word.rstrip(string.punctuation)
    return f'*{core}*{word[len(core) :]}'


def captions(items: list[dict], fps: float, keywords: list[str]) -> list[dict]:
    """Fragmentos de hasta 3 palabras, 28 caracteres o 1,2 s, cortados tras la puntuación, sin superponerse."""
    keys = {normal(word) for word in keywords}
    chunks: list[list[dict]] = []
    for item in items:
        current = chunks[-1] if chunks else None
        if current is not None and not current[-1]['word'].endswith(BREAK_AFTER):
            text = ' '.join(word['word'] for word in [*current, item])
            if len(current) < MAX_WORDS and len(text) <= MAX_CHARS and item['end'] - current[0]['start'] <= MAX_SECONDS:
                current.append(item)
                continue
        chunks.append([item])
    out = [
        {
            'at': round(chunk[0]['start'] * fps),
            'until': round(chunk[-1]['end'] * fps),
            'text': ' '.join(_mark(word['word'], keys) for word in chunk),
        }
        for chunk in chunks
    ]
    for chunk, following in zip(out, out[1:], strict=False):
        chunk['until'] = min(chunk['until'], following['at'])
    return out


def _find(items: list[dict], text: str) -> int:
    tokens = [normal(part) for part in text.split()]
    names = [normal(item['word']) for item in items]
    for index in range(len(names) - len(tokens) + 1):
        if names[index : index + len(tokens)] == tokens:
            return index
    raise BeatWordNotFound(text)


def beats(items: list[dict], requested: list[dict], fps: float, end_frame: int) -> list[dict]:
    """Cada beat en el cuadro de su palabra (`word`: índice; `text`: primera aparición), hasta el siguiente."""
    placed = []
    for beat in requested:
        index = beat['word'] if 'word' in beat else _find(items, beat['text'])
        if not 0 <= index < len(items):
            raise BeatWordNotFound(str(index))
        at = round(items[index]['start'] * fps)
        placed.append({'at': at, 'until': 0, 'component': beat['component'], 'props': beat.get('props', {})})
    placed.sort(key=lambda beat: beat['at'])
    return [
        {**beat, 'until': following['at'] if following else end_frame}
        for beat, following in zip(placed, [*placed[1:], None], strict=True)
    ]
