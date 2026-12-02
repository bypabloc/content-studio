"""Render de una composición (spec 048, D-6): prepara los SFX, corre render.mjs con el Node del motor y
traduce su avance.

Uso: python -m content_studio.motion.render_main --composition ID --format 9x16 --props '{}' --out-dir DIR
Sale con 0 y deja `<composición>-<formato>.mp4` y `result.json`; con 3 si Node falla.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

from content_studio.common import ffmpeg, progress
from content_studio.media import normalize
from content_studio.motion import bundle_cache, catalog, engine, sfx, track

SCRIPT = catalog.PROJECT / 'scripts' / 'render.mjs'
ENTRY = catalog.PROJECT / 'src' / 'index.ts'
LOCK = catalog.PROJECT / 'package-lock.json'
THEME_SFX = 'violet-night'
FAILED = 3
TAIL_SECONDS = 1.5  # el video dura la narración y 1,5 s más para el cierre (spec 050, AC-4)


def _public(out_dir: Path) -> Path:
    """Copia los SFX del tema (sintetizados una vez en la carpeta del motor) al `public/` del trabajo."""
    public = out_dir / 'public'
    target = public / 'sfx' / THEME_SFX
    target.mkdir(parents=True, exist_ok=True)
    for path in sfx.ensure(engine.home() / 'sfx' / THEME_SFX):
        shutil.copyfile(path, target / path.name)
    return public


def _measure(path: Path) -> dict:
    width, height = ffmpeg.video_size(path)
    return {
        'width': width,
        'height': height,
        'fps': float(Fraction(ffmpeg.frame_rate(path))),
        'duration_s': round(ffmpeg.probe_duration(path), 3),
    }


def _relay(line: str) -> None:
    """Una línea de avance de render.mjs pasa a progress.emit; el resto va al log tal cual."""
    try:
        data = json.loads(line)
    except ValueError:
        data = None
    if isinstance(data, dict) and 'progress' in data:
        progress.emit(min(float(data['progress']), 0.99), str(data.get('stage', 'rendering')))
    elif line.strip():
        print(line.rstrip(), file=sys.stderr)


def audio_props(public: Path, media: dict, props: dict, fps: float) -> dict:
    """Copia narración y música a `public/media/` y suma `audio`, `captions`, `beats` y `durationInFrames`."""
    folder = public / 'media'
    folder.mkdir(parents=True, exist_ok=True)
    audio: dict = {'musicVolume': media['music_volume']}
    for key in ('narration', 'music'):
        if media.get(key):
            source = Path(media[key])
            shutil.copyfile(source, folder / f'{key}{source.suffix}')
            audio[key] = f'media/{key}{source.suffix}'
    frames = round((ffmpeg.probe_duration(media['narration']) + TAIL_SECONDS) * fps)
    words = track.words(json.loads(Path(media['words']).read_text(encoding='utf-8')))
    return {
        **props,
        'audio': audio,
        'durationInFrames': frames,
        'captions': track.captions(words, fps, props.get('keywords', [])),
        'beats': track.beats(words, props.get('beats', []), fps, frames),
    }


def _bundle_flags() -> tuple[list[str], Path, Path]:
    """`--bundle` si la clave ya tiene carpeta; si no, `--bundle-out` a una carpeta parcial que se publica al final."""
    folder = bundle_cache.folder(bundle_cache.key(ENTRY.parent, LOCK))
    if folder.is_dir():
        return ['--bundle', str(folder)], folder, folder
    partial = folder.with_name(f'{folder.name}.partial')
    shutil.rmtree(partial, ignore_errors=True)
    return ['--bundle-out', str(partial)], partial, folder


def _publish(partial: Path, folder: Path, ok: bool) -> None:
    """Deja el bundle nuevo en su carpeta y borra los anteriores; si Node falló, borra el parcial."""
    if partial == folder:
        return
    if ok and partial.is_dir() and not folder.exists():
        partial.rename(folder)
        bundle_cache.prune(keep=folder)
    shutil.rmtree(partial, ignore_errors=True)


def _run(command: list[str]) -> int:
    with subprocess.Popen(
        command, cwd=catalog.PROJECT, stdout=subprocess.PIPE, stdin=subprocess.DEVNULL, text=True, encoding='utf-8'
    ) as proc:
        for line in proc.stdout or []:
            _relay(line)
    return proc.returncode


def _stills(composition: str, fmt: str, out_dir: Path, frames: list[int]) -> dict | None:
    """El documento de los cuadros fijos (spec 051, AC-2), o None si falta algún PNG."""
    images = {frame: out_dir / f'{composition}-{fmt}-{frame}.png' for frame in frames}
    if not all(path.is_file() for path in images.values()):
        return None
    stills = [{'frame': frame, 'path': str(path)} for frame, path in images.items()]
    width, height = catalog.FORMATS[fmt]
    return {'stills': stills, 'width': width, 'height': height}


def render(
    composition: str, fmt: str, props: dict, out_dir: Path, media: dict | None = None, frames: list[int] | None = None
) -> int:
    """Corre el render (o los cuadros de `frames`) y escribe `result.json`; 0 si salió bien, 3 si Node falló."""
    out_dir = out_dir.resolve()  # Node corre con cwd en server/motion/: una ruta relativa apuntaría ahí
    out_dir.mkdir(parents=True, exist_ok=True)
    progress.emit(0, 'preparing')
    public = _public(out_dir)
    if media and media.get('narration'):
        props = audio_props(public, media, props, (catalog.find(composition) or {}).get('fps', 30))
    props_file = out_dir / 'props.json'
    props_file.write_text(json.dumps({**props, 'format': fmt}, ensure_ascii=False), encoding='utf-8')
    final = out_dir / f'{composition}-{fmt}.mp4'
    output = out_dir / 'render-raw.mp4' if media and media.get('narration') else final
    if frames:
        output = out_dir / f'{composition}-{fmt}-{{frame}}.png'
    flags, partial, folder = _bundle_flags()
    command = [
        str(engine.node()),
        str(SCRIPT),
        *('--entry', str(ENTRY), '--composition', composition, '--props', str(props_file)),
        *('--public-dir', str(public), '--modules', str(engine.modules()), '--out', str(output)),
        *flags,
        *(['--still', ','.join(str(frame) for frame in frames)] if frames else []),
    ]
    code = _run(command)
    _publish(partial, folder, code == 0)
    document = _stills(composition, fmt, out_dir, frames) if frames else None
    if code != 0 or not (document if frames else output.is_file()):
        print(f'Remotion render failed with exit {code}. See the lines above.', file=sys.stderr)
        return FAILED
    if document is None and output != final:
        progress.emit(0.99, 'normalizing')
        normalize.normalize(output, final, target=normalize.target_lufs('youtube'))  # -14 LUFS, copia el video
        output.unlink(missing_ok=True)
    document = document or {'path': str(final), **_measure(final)}
    (out_dir / 'result.json').write_text(json.dumps(document, ensure_ascii=False, indent=2), encoding='utf-8')
    progress.emit(1, 'done')
    return 0


def main(argv: list[str] | None = None) -> int:
    """Lee los argumentos del servicio y corre el render."""
    ap = argparse.ArgumentParser(prog='motion-render', description='render a Remotion composition')
    ap.add_argument('--composition', required=True)
    ap.add_argument('--format', required=True, choices=sorted(catalog.FORMATS))
    ap.add_argument('--props', default='{}', help='JSON object with the composition props')
    ap.add_argument('--out-dir', required=True, type=Path)
    ap.add_argument('--narration', type=Path)
    ap.add_argument('--words', type=Path)
    ap.add_argument('--music', type=Path)
    ap.add_argument('--music-volume', type=float, default=0.18)
    ap.add_argument('--still', help='comma-separated frames: one PNG each instead of the video (spec 051)')
    args = ap.parse_args(argv)
    frames = [int(frame) for frame in args.still.split(',')] if args.still else None
    media = {'narration': args.narration, 'words': args.words, 'music': args.music, 'music_volume': args.music_volume}
    return render(args.composition, args.format, json.loads(args.props), args.out_dir, media, frames)


if __name__ == '__main__':
    sys.exit(main())
