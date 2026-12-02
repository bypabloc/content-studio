"""Réplica contra referencia (spec 049, AC-7)."""

import json

import pytest

from content_studio.motion import compare


def _folder(path, colors, frames):
    path.mkdir()
    (path / 'palette.json').write_text(json.dumps({'colors': colors}), encoding='utf-8')
    scenes = [{'start': 0, 'end': 1, 'frames': f} for f in frames]
    (path / 'cuts.json').write_text(json.dumps({'scenes': scenes}), encoding='utf-8')
    return path


def test_ac7_compare_folders(tmp_path):
    """AC-7: el más cercano con su ΔE (0 si es igual, 100 de negro a blanco) y el cociente de escenas."""
    ref = _folder(tmp_path / 'ref', [{'hex': '#000000', 'share': 0.7}, {'hex': '#8985CB', 'share': 0.3}], [150, 150])
    own = _folder(tmp_path / 'own', [{'hex': '#FFFFFF', 'share': 0.5}, {'hex': '#8985CB', 'share': 0.5}], [165, 165])

    result = compare.compare(ref, own)

    assert result['colors'][1] == {'ref': '#8985CB', 'share': 0.3, 'own': '#8985CB', 'delta_e': 0.0}
    assert result['colors'][0]['delta_e'] == pytest.approx(compare.delta_e('#000000', '#8985CB'), abs=0.01)
    assert compare.delta_e('#000000', '#FFFFFF') == pytest.approx(100, abs=0.01)
    assert result['scene_frames'] == {'ref': 150, 'own': 165, 'ratio': 1.1}


def test_missing_analysis_raises(tmp_path):
    with pytest.raises(compare.AnalysisNotFound):
        compare.compare(tmp_path, tmp_path)
