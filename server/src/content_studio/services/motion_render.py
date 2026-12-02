"""Servicio `motion.render` (spec 048, D-12): render de una composición de Remotion en la cola, sin candado de GPU.

El trabajo corre `content_studio.motion.render_main` y deja `<composición>-<formato>.mp4` y `result.json`.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from content_studio.motion import catalog, engine, track

RESOURCE = 'cpu'  # Chrome headless y ffmpeg: no carga modelos (la transcripción va antes, en su trabajo: D-2)
DEFAULT_MUSIC_VOLUME = 0.18  # ≈ -15 dB bajo la voz (spec 050, D-4)


def validate(params: dict[str, Any]) -> list[dict[str, Any]]:
    """Errores como {'code', 'params'}: composición, formato, props y motor instalado."""
    composition = params.get('composition')
    entry = catalog.find(composition) if isinstance(composition, str) else None
    if entry is None:
        return [{'code': 'unknown_composition', 'params': {'composition': str(composition)}}]
    errors: list[dict[str, Any]] = []
    fmt = params.get('format', entry['formats'][0])
    if fmt not in entry['formats']:
        errors.append({'code': 'unknown_motion_format', 'params': {'format': str(fmt)}})
    if not isinstance(params.get('props', {}), dict):
        errors.append({'code': 'invalid_motion_props', 'params': {}})
    if entry.get('requires') and not errors:
        errors += _audio_errors(entry, params)
    if not engine.ready():
        errors.append({'code': 'motion_engine_missing', 'params': {}})
    return errors


def _audio_errors(entry: dict, params: dict[str, Any]) -> list[dict[str, Any]]:
    """Narración, palabras y música de una composición con `requires` (spec 050, AC-3)."""
    missing = [name for name in entry['requires'] if not params.get(name)]
    if missing:
        return [{'code': 'missing_motion_audio', 'params': {'composition': entry['id'], 'missing': ', '.join(missing)}}]
    for key in ('narration', 'words', 'music'):
        if params.get(key) and not Path(params[key]).is_file():
            return [{'code': 'input_not_found', 'params': {'path': str(params[key])}}]
    volume = params.get('music_volume', DEFAULT_MUSIC_VOLUME)
    if isinstance(volume, bool) or not isinstance(volume, (int, float)) or not 0 <= volume <= 1:
        return [{'code': 'invalid_music_volume', 'params': {}}]
    if not params.get('words'):
        return []
    try:
        words = track.words(json.loads(Path(params['words']).read_text(encoding='utf-8')))
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        words = []
    if not words:
        return [{'code': 'invalid_words_file', 'params': {'path': str(params['words'])}}]
    try:
        track.beats(words, params.get('props', {}).get('beats', []), entry['fps'], 0)
    except track.BeatWordNotFound as error:
        return [{'code': 'beat_word_not_found', 'params': {'text': error.text}}]
    except (KeyError, TypeError, AttributeError):
        return [{'code': 'invalid_motion_props', 'params': {}}]
    return []


def build_command(params: dict[str, Any], output_dir: Path) -> list[str]:
    """Comando de `render_main` con la composición, el formato (por defecto el primero del catálogo) y las props."""
    composition = params['composition']
    entry = catalog.find(composition) or {'formats': ['9x16']}  # validate ya rechazó una composición desconocida
    fmt = params.get('format') or entry['formats'][0]
    return [
        sys.executable,
        '-m',
        'content_studio.motion.render_main',
        '--composition',
        composition,
        '--format',
        fmt,
        '--props',
        json.dumps(params.get('props', {}), ensure_ascii=False),
        '--out-dir',
        str(output_dir),
        *_media_flags(params),
    ]


def _media_flags(params: dict[str, Any]) -> list[str]:
    flags = []
    for key in ('narration', 'words', 'music'):
        if params.get(key):
            flags += [f'--{key}', str(params[key])]
    if params.get('music'):
        flags += ['--music-volume', str(params.get('music_volume', DEFAULT_MUSIC_VOLUME))]
    return flags


def result(output_dir: Path) -> str | None:
    """El `result.json` del render para `jobs.result`; None si falta o no es JSON."""
    try:
        text = (output_dir / 'result.json').read_text(encoding='utf-8')
        json.loads(text)
    except (OSError, ValueError):
        return None
    return text
