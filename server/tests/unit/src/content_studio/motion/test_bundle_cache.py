"""Caché del bundle de Remotion (spec 051, AC-1)."""

from content_studio.motion import bundle_cache, render_main


def _project(tmp_path):
    src = tmp_path / 'project' / 'src'
    (src / 'themes').mkdir(parents=True)
    (src / 'index.ts').write_text('export {};', encoding='utf-8')
    (src / 'themes' / 'a.tsx').write_text('a', encoding='utf-8')
    lock = tmp_path / 'project' / 'package-lock.json'
    lock.write_text('{}', encoding='utf-8')
    return src, lock


def test_ac1_cache_key_and_reuse(fake_node, monkeypatch, tmp_path):
    """AC-1: la clave no cambia sin cambios, cambia con src/ o el lock, y con la carpeta presente se pasa --bundle."""
    src, lock = _project(tmp_path)
    first = bundle_cache.key(src, lock)
    assert bundle_cache.key(src, lock) == first
    (src / 'themes' / 'a.tsx').write_text('b', encoding='utf-8')
    second = bundle_cache.key(src, lock)
    assert second != first
    lock.write_text('{"v": 2}', encoding='utf-8')
    assert bundle_cache.key(src, lock) not in (first, second)

    calls = []
    real_popen = render_main.subprocess.Popen

    def popen(command, **kwargs):
        calls.append(command)
        return real_popen(command, **kwargs)

    monkeypatch.setattr(render_main.subprocess, 'Popen', popen)
    monkeypatch.setattr(render_main, 'ENTRY', src / 'index.ts')
    monkeypatch.setattr(render_main, 'LOCK', lock)
    args = ['--composition', 'violet-night-catalog', '--format', '9x16']

    assert render_main.main([*args, '--out-dir', str(tmp_path / 'job1')]) == 0
    folder = bundle_cache.folder(bundle_cache.key(src, lock))
    assert '--bundle-out' in calls[0] and '--bundle' not in calls[0]
    assert folder.is_dir()

    assert render_main.main([*args, '--out-dir', str(tmp_path / 'job2')]) == 0
    assert calls[1][calls[1].index('--bundle') + 1] == str(folder)
    assert '--bundle-out' not in calls[1]


def test_ac1_prune_keeps_only_the_last(monkeypatch, tmp_path):
    """AC-1: al crear una clave nueva se borra la carpeta de la anterior."""
    monkeypatch.setattr(bundle_cache.engine, 'home', lambda: tmp_path / 'engine')
    old, new = bundle_cache.folder('aaaa'), bundle_cache.folder('bbbb')
    old.mkdir(parents=True)
    new.mkdir(parents=True)
    (old.parent / 'otro').mkdir()

    bundle_cache.prune(keep=new)

    assert not old.exists()
    assert new.is_dir()
    assert (old.parent / 'otro').is_dir()
