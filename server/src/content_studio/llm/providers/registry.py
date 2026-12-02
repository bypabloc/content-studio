"""Los proveedores del asistente y cómo se elige uno por tarea (spec 042, D-2 y D-8)."""

from __future__ import annotations

import sqlite3
import time
from pathlib import Path

from content_studio.db import settings
from content_studio.llm import models, quota
from content_studio.llm.providers.agy import AgyProvider
from content_studio.llm.providers.base import Provider
from content_studio.llm.providers.chatgpt import ChatgptProvider
from content_studio.llm.providers.claude import ClaudeProvider
from content_studio.llm.providers.codex import CodexProvider
from content_studio.llm.providers.local import LocalProvider

LOCAL = 'local'
PROVIDERS: dict[str, type[Provider]] = {
    LOCAL: LocalProvider,
    'claude': ClaudeProvider,
    'codex': CodexProvider,
    'agy': AgyProvider,
    'chatgpt': ChatgptProvider,
}
GROUPS = {
    'script_review': 'script',
    'music_caption': 'music',
    'subtitles_translate': 'subtitles',
    'subtitles_correct': 'subtitles',
    'subtitles_keywords': 'subtitles',
    'publish': 'publish',
    'script_audit': 'script',
    'job_diagnose': 'general',
    'script_draft': 'script',
    'motion_props': 'script',
    'library_tags': 'general',
    'chat': 'general',
}
CACHE_SECONDS = 60.0
_cache: tuple[float, list[dict]] | None = None


def resolve(conn: sqlite3.Connection, task: str, params: dict) -> tuple[str, str | None]:
    """El proveedor y el modelo de una tarea: los de `params` si vienen; si no, los de Ajustes para su grupo.

    Un `provider` explícito se conserva aunque no exista (la validación lo rechaza); uno inválido de Ajustes es local.
    """
    chosen = params.get('provider')
    if not chosen:
        stored = settings.get(conn, f'llm.provider.{GROUPS[task]}', LOCAL)
        chosen = stored if isinstance(stored, str) and stored in PROVIDERS else LOCAL
    model = params.get('model')
    if not model and chosen != LOCAL:
        stored_model = settings.get(conn, f'llm.model.{chosen}')
        model = stored_model if isinstance(stored_model, str) and stored_model else None
    return chosen, model


def create(provider: str) -> Provider:
    """Un proveedor de suscripción listo para `send` (el local corre por `client.chat`)."""
    return PROVIDERS[provider]()  # type: ignore[call-arg]


def status_all(conn: sqlite3.Connection, root: Path, refresh: bool = False) -> list[dict]:
    """El estado de cada proveedor, con caché de 60 s: cada consulta lanza los CLIs."""
    global _cache
    if not refresh and _cache is not None and time.monotonic() - _cache[0] < CACHE_SECONDS:
        return _cache[1]
    found = []
    for name, kind in PROVIDERS.items():
        if name == LOCAL:
            provider: Provider = LocalProvider(root, models.selected(conn))
        elif kind is ChatgptProvider:
            provider = ChatgptProvider(conn)  # su estado es el registro de esta base, no un CLI
        else:
            provider = kind()  # type: ignore[call-arg]
        described = provider.describe()
        described['quota'] = described.get('quota') or quota.load(conn, name)  # spec 058: Claude y ChatGPT, guardada
        found.append(described)
    _cache = (time.monotonic(), found)
    return found
