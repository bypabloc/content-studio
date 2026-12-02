"""--evaluate (spec 013, D-7): cada bloque lo transcribe el servicio de faster-whisper, junto a su audio."""

from __future__ import annotations

import json

from content_studio.narration.evaluation import review


def test_transcribe_leaves_next_to_each_block_the_text_the_service_heard(tmp_path, monkeypatch):
    calls = []

    def heard(path, *, model, language):
        calls.append((path.name, model, language))
        return f'texto de {path.stem}'

    monkeypatch.setattr(review.transcribe_main, 'transcribe_text', heard)
    wavs = [tmp_path / '01.wav', tmp_path / '02.wav']

    review.transcribe(wavs, 'es', 'large-v3-turbo')

    assert json.loads((tmp_path / '02.json').read_text(encoding='utf-8')) == {'text': 'texto de 02'}
    assert calls == [('01.wav', 'large-v3-turbo', 'es'), ('02.wav', 'large-v3-turbo', 'es')]


def test_ac4_review_compares_against_spoken(tmp_path):
    """AC-4 (spec 054): con léxico, whisper oye la lectura y se compara con `spoken`, no con la palabra escrita."""
    import numpy as np

    output = tmp_path / 'narracion.wav'
    folder = tmp_path / 'whisper' / 'narracion'
    folder.mkdir(parents=True)
    (folder / '01.json').write_text(json.dumps({'text': 'Abre cubernetis en la nube.'}), encoding='utf-8')
    voice = (0.1 * np.sin(np.arange(48000 * 2) / 10)).astype(np.float32)
    g = {
        'output': output,
        'secs': [{'text': 'Abre Kubernetes en la nube.', 'spoken': 'Abre cubernetis en la nube.'}],
        'audios': [voice],
        'sr': 48000,
        'language': 'es',
    }

    problems, failed = review.review(g)

    assert problems == [] and failed == []


def test_ac4_whisper_writing_the_written_word_is_not_an_error(tmp_path):
    """AC-4 (spec 054): medido el 2026-12-01, whisper oyó «ese cu ele y cubernetis» y escribió «SQL y Kubernetes». La
    evaluación compara con `text` y con `spoken`, y se queda con la que coincide mejor."""
    import numpy as np

    output = tmp_path / 'narracion.wav'
    folder = tmp_path / 'whisper' / 'narracion'
    folder.mkdir(parents=True)
    (folder / '01.json').write_text(json.dumps({'text': 'Hoy vemos SQL y Kubernetes.'}), encoding='utf-8')
    voice = (0.1 * np.sin(np.arange(48000 * 2) / 10)).astype(np.float32)
    secs = [{'text': 'Hoy vemos SQL y Kubernetes.', 'spoken': 'Hoy vemos ese cu ele y cubernetis.'}]
    g = {'output': output, 'secs': secs, 'audios': [voice], 'sr': 48000, 'language': 'es'}

    assert review.review(g) == ([], [])
