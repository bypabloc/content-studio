"""Recorte del silencio final (ffmpeg) y la red de voz con demucs (--evaluate, en los venvs que traen demucs).

La red (spec 053): medir la voz, regenerar lo que canta y, si sigue cantando, quedarse con el stem sin voz.
"""

from __future__ import annotations

import subprocess
from collections.abc import Callable
from pathlib import Path
from typing import Any

SILENCE_DB = -50  # por debajo de esto, la cola final se considera silencio y se recorta

# --evaluate: demucs separa el stem de voz; si suena por encima del umbral, la pista tiene voz.
# Whisper se descartó: alucina frases ("Outro Music") sobre música instrumental.
VOICE_MAX_DB = -25  # criterio: voz relativa a la mezcla. Medido: instrumentales de -35 a -44, cantada -5


def trim_silence(path: Path) -> float:
    """Quita la cola final por debajo de SILENCIO_DB, en el lugar. Devuelve los segundos que quedan."""
    tmp = path.with_suffix('.trimmed.wav')
    audio_filter = f'areverse,silenceremove=start_periods=1:start_threshold={SILENCE_DB}dB,areverse'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', path, '-af', audio_filter, tmp], check=True)
    tmp.replace(path)
    dur = subprocess.run(
        ['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return float(dur)


def _separate(model: Any, path: Path) -> tuple[Any, Any, int]:
    """(stems de htdemucs ya desnormalizados, la mezcla a la frecuencia del modelo, la frecuencia original)."""
    import soundfile as sf
    import torch
    import torchaudio
    from demucs.apply import apply_model

    data, sr = sf.read(path, dtype='float32', always_2d=True)  # soundfile: torchaudio.load exige torchcodec
    wav = torch.from_numpy(data.T)
    if wav.shape[0] == 1:  # htdemucs separa en estéreo
        wav = wav.repeat(2, 1)
    wav = torchaudio.functional.resample(wav, sr, model.samplerate)
    ref = wav.mean(0)  # demucs separa mal sin esta normalización (todo salía a -75 dB)
    with torch.no_grad():
        sources = apply_model(model, ((wav - ref.mean()) / ref.std())[None], device='cuda', split=True)[0]
    return sources * ref.std() + ref.mean() / len(model.sources), wav, sr


def voice_relative_db(model: Any, path: Path) -> float:
    """Nivel del stem de voz (htdemucs) respecto de la mezcla, en dB. ~0 = canta; muy negativo = instrumental."""
    import torch

    sources, wav, _ = _separate(model, path)
    voice = sources[model.sources.index('vocals')]

    def rms_db(x: Any) -> float:
        return 20 * torch.log10(x.pow(2).mean().sqrt() + 1e-9).item()

    return rms_db(voice) - rms_db(wav)


def remove_voice(outputs: list[Path]) -> None:
    """Reemplaza cada pista por la suma de sus stems sin voz (spec 053, D-1), con su frecuencia, canales, formato y
    duración. Una pista que no existe se salta."""
    import soundfile as sf
    import torchaudio
    from demucs.pretrained import get_model

    model = get_model('htdemucs').eval()
    for path in (p for p in outputs if p.exists()):
        info = sf.info(path)
        sources, _, sr = _separate(model, path)
        rest = sum(sources[i] for i, name in enumerate(model.sources) if name != 'vocals')
        out = torchaudio.functional.resample(rest, model.samplerate, sr)[: info.channels, : info.frames]
        sf.write(path, out.T.cpu().numpy(), sr, subtype=info.subtype)
        print(f'  VOICE REMOVED {path.name}: kept the instrumental stems (demucs)', flush=True)


def guard(
    outputs: list[Path],
    regenerate: Callable[[list[Path]], None],
    retries: int,
    measure: Callable[[list[Path]], list[Path]],
    strip: Callable[[list[Path]], None],
) -> tuple[list[Path], list[Path]]:
    """La red de voz (spec 053, D-4): mide, regenera hasta `retries` veces lo que canta, quita la voz de lo que siga
    cantando y lo vuelve a medir. Devuelve (pistas que siguen con voz, pistas a las que se les quitó la voz)."""
    pending = measure(outputs)
    for _ in range(retries):
        if not pending:
            break
        print(f'Regenerating {len(pending)} track(s) with voice...', flush=True)
        regenerate(pending)
        pending = measure(pending)
    if not pending:
        return [], []
    existing = [p for p in pending if p.exists()]
    strip(existing)
    still = measure(pending)
    return still, [p for p in existing if p not in still]


def free_gpu() -> None:
    """Demucs necesita la VRAM que dejó el modelo de música."""
    import gc

    import torch

    gc.collect()
    torch.cuda.empty_cache()


def with_voice(outputs: list[Path]) -> list[Path]:
    """Devuelve las pistas donde se oye una voz (demucs, un solo modelo cargado).
    Una pista que no existe (la generación falló) también se devuelve, para reintentarla."""
    from demucs.pretrained import get_model

    print(f'Evaluating {len(outputs)} track(s) with demucs (threshold {VOICE_MAX_DB} dB)...', flush=True)
    model = get_model('htdemucs').eval()
    bad = []
    for s in outputs:
        if not s.exists():
            print(f'  MISSING {s.name}: not generated')
            bad.append(s)
            continue
        db = voice_relative_db(model, s)
        con = db > VOICE_MAX_DB
        print(f'  {"VOICE" if con else "ok   "} {s.name}: voice {db:.1f} dB relative to the mix')
        bad += [s] if con else []
    return bad
