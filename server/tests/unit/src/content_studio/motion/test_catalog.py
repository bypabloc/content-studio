"""Catálogo versionado de composiciones (spec 048, AC-5)."""

from content_studio.motion import catalog


def test_ac5_catalog_shape():
    """AC-5: id único, tema, 30 fps, duración, formatos admitidos y props como esquema JSON de objeto."""
    entries = catalog.load()

    assert entries
    assert len({entry['id'] for entry in entries}) == len(entries)
    for entry in entries:
        assert entry['theme']
        assert entry['fps'] == 30
        assert entry['durationInFrames'] > 0
        assert entry['formats'] and set(entry['formats']) <= set(catalog.FORMATS)
        assert entry['props']['type'] == 'object'


def test_find_returns_the_entry_or_none():
    assert catalog.find('violet-night-catalog')['theme'] == 'violet-night'
    assert catalog.find('nope') is None
