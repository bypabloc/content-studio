"""GET /motion/compositions: el catálogo de Remotion y si el motor está listo (spec 051, AC-3)."""

from __future__ import annotations

from fastapi import APIRouter

from content_studio.motion import catalog, engine

router = APIRouter()
FIELDS = ('id', 'theme', 'formats', 'requires', 'fps')


@router.get('/motion/compositions')
def compositions() -> dict:
    """Las composiciones de `catalog.json` con su duración en segundos y el esquema de props; responde sin el motor."""
    items = [
        {
            **{key: entry[key] for key in FIELDS},
            'duration_s': entry['durationInFrames'] / entry['fps'],
            'props': entry['props'],
        }
        for entry in catalog.load()
    ]
    return {'engine_ready': engine.ready(), 'compositions': items}
