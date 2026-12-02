"""Registro de motores de música (spec 053, AC-4): HeartMuLa también pasa por la red de voz de demucs."""

from __future__ import annotations

from content_studio.engines import recipes
from content_studio.music.engines.registry import MODELS


def test_ac4_heartmula_evaluates_with_demucs():
    assert MODELS['heartmula'].evaluates
    packages = [p for step in recipes.load('heartmula').steps if step.get('kind') == 'pip' for p in step['packages']]
    assert 'demucs==4.1.0' in packages
    deps = {'julius==0.2.8', 'einops==0.8.2', 'lameenc==1.9.0', 'openunmix==1.3.0', 'dora-search==0.1.13'}
    assert deps <= set(packages)
