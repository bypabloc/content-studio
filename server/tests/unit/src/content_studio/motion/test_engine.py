"""Rutas del motor remotion (spec 048)."""

from content_studio.motion import engine


def test_paths_live_in_the_managed_engine_folder(tmp_path, monkeypatch):
    monkeypatch.setattr(engine.paths, 'engines_dir', lambda *args: tmp_path)

    assert engine.home() == tmp_path / 'remotion' / 'motion'
    assert engine.node().name == 'node.exe'
    assert engine.node().is_relative_to(engine.home() / 'node')
    assert engine.modules() == engine.home() / 'app' / 'node_modules'
    assert not engine.ready()


def test_ready_needs_node_and_the_renderer(tmp_path, monkeypatch):
    monkeypatch.setattr(engine.paths, 'engines_dir', lambda *args: tmp_path)
    monkeypatch.setattr(engine.installer, 'managed_ready', lambda recipe, root: True)
    engine.node().parent.mkdir(parents=True)
    engine.node().write_bytes(b'')

    assert not engine.ready()
    (engine.modules() / '@remotion' / 'renderer').mkdir(parents=True)
    assert engine.ready()
