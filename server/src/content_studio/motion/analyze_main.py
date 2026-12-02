"""Análisis de un video de referencia (spec 049): paleta, cortes, eventos de sonido, hojas, tiras y ficha.

Uso: python -m content_studio.motion.analyze_main --input VIDEO --out-dir DIR [--scene-threshold 0.3]
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

from content_studio.common import ffmpeg, progress
from content_studio.motion import audio_events, cuts, palette, sheets, style_card


def _run(command: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(command, capture_output=True, check=True, stdin=subprocess.DEVNULL)


def _text(data: bytes) -> str:
    return data.decode('utf-8', errors='replace')


def _write(path: Path, document: dict) -> None:
    path.write_text(json.dumps(document, ensure_ascii=False, indent=2), encoding='utf-8')


def analyze(video: Path, out_dir: Path, threshold: float = 0.3) -> dict:
    """Corre cada medición y deja sus archivos en `out_dir`; devuelve el resumen para `result.json`."""
    out_dir.mkdir(parents=True, exist_ok=True)
    duration = ffmpeg.probe_duration(video)
    fps = float(Fraction(ffmpeg.frame_rate(video)))
    progress.emit(0.05, 'palette')
    colors = palette.kmeans(palette.sample(video))
    _write(out_dir / 'palette.json', {'colors': colors, 'frames': int(duration), 'size': [96, 170]})
    progress.emit(0.3, 'cuts')
    hard = cuts.parse(_text(_run([*cuts.command(video, threshold), '-f', 'null', '-']).stderr), fps)
    soft = cuts.gaps(_run(cuts.gap_command(video)).stdout, fps)
    found = cuts.merge(hard, soft)
    cut_doc = {'fps': fps, 'threshold': threshold, 'cuts': found, 'scenes': cuts.scenes(found, duration, fps)}
    _write(out_dir / 'cuts.json', cut_doc)
    progress.emit(0.55, 'sound')
    if ffmpeg.has_audio_stream(video):
        audio = audio_events.summarize(audio_events.windows(_text(_run(audio_events.command(video)).stdout)))
    else:
        audio = {'events': [], 'per_minute': 0.0, 'bed_db': None}
    _write(out_dir / 'audio-events.json', audio)
    progress.emit(0.8, 'sheets')
    commands = sheets.contact_commands(video, duration, out_dir) + sheets.strip_commands(video, found, fps, out_dir)
    for command in commands:
        _run(command)
    made = {
        'contact': sorted(path.name for path in out_dir.glob('contact-*.png')),
        'strips': sorted(path.name for path in out_dir.glob('strip-*.png')),
    }
    text = style_card.render(video.stem, duration, fps, colors, cut_doc, audio, made)
    (out_dir / 'ficha.md').write_text(text, encoding='utf-8')
    events = len(audio['events'])
    return {'path': str(out_dir / 'ficha.md'), 'colors': len(colors), 'cuts': len(found), 'events': events}


def main(argv: list[str] | None = None) -> int:
    """Lee los argumentos del servicio y escribe `result.json` al terminar."""
    ap = argparse.ArgumentParser(prog='motion-analyze', description='measure a reference video for a motion theme')
    ap.add_argument('--input', required=True, type=Path)
    ap.add_argument('--out-dir', required=True, type=Path)
    ap.add_argument('--scene-threshold', type=float, default=0.3)
    args = ap.parse_args(argv)
    summary = analyze(args.input, args.out_dir, args.scene_threshold)
    _write(args.out_dir / 'result.json', summary)
    progress.emit(1, 'done')
    return 0


if __name__ == '__main__':
    sys.exit(main())
