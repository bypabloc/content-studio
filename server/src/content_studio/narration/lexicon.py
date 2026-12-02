"""Léxico de pronunciación (spec 054): cómo se lee cada palabra, aplicado al texto antes del motor. Solo stdlib.

El usuario lo guarda en el ajuste `narration.lexicon` (`{palabra: lectura}`). Cada segmento conserva su `text` (lo
que muestran la UI y los subtítulos) y suma `spoken` (lo que lee el motor y contra lo que se evalúa).
"""

from __future__ import annotations

import re

MARK = re.compile(r'(\[[^\]]*\])')  # las marcas del guion ([pausa: 1], [emphasis]…) no se tocan


def apply(text: str, entries: dict[str, str]) -> str:
    """El texto con cada palabra del léxico reemplazada por su lectura: palabra completa, sin distinguir mayúsculas,
    la entrada más larga primero y fuera de las marcas.

    >>> apply('Usa SQL y sql.', {'SQL': 'ese cu ele'})
    'Usa ese cu ele y ese cu ele.'
    >>> apply('Usa SQLite [estilo: sql].', {'sql': 'X'})
    'Usa SQLite [estilo: sql].'
    """
    readings = {word.strip().lower(): reading for word, reading in entries.items() if word.strip()}
    if not readings:
        return text
    words = sorted(readings, key=len, reverse=True)
    pattern = re.compile(r'(?<!\w)(' + '|'.join(re.escape(word) for word in words) + r')(?!\w)', re.IGNORECASE)
    parts = MARK.split(text)
    return ''.join(
        part if MARK.fullmatch(part) else pattern.sub(lambda m: readings[m.group(0).lower()], part) for part in parts
    )


def speak(secs: list[dict], entries: dict[str, str] | None) -> list[dict]:
    """Los segmentos con `spoken`, el texto que lee el motor. Sin léxico no se agrega nada (el guion queda igual)."""
    if not entries:
        return secs
    return [{**sec, 'spoken': apply(sec['text'], entries)} for sec in secs]
