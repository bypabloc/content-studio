"""Importa un tramo de audio o video como toma (spec 010, D-4 y AC-6), con permiso del dueño."""

from __future__ import annotations

import json
import sqlite3
import subprocess
import tempfile
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request
from pydantic import BaseModel, Field

from content_studio import messages
from content_studio.api.deps import get_conn
from content_studio.api.errors import ApiError
from content_studio.api.routes.voices import _profile, _style
from content_studio.common import ffmpeg
from content_studio.db import jobs as store
from content_studio.jobs import queue
from content_studio.narration import profile_takes, profiles, span_suggest

router = APIRouter()
MIN_SPAN, MAX_SPAN = (int(value) for value in profile_takes.IMPORT_SPAN)  # s: la guía pide tomas de 8 a 12 s


class ImportIn(BaseModel):
    """Un tramo de un audio o un video, con el permiso del dueño (D-4)."""

    path: str
    start: float = Field(ge=0)
    end: float = Field(gt=0)
    style: str
    consent: bool = False


@router.post('/voices/profiles/{slug}/import', status_code=201)
def import_span(
    slug: str, body: ImportIn, request: Request, conn: Annotated[sqlite3.Connection, Depends(get_conn)]
) -> dict:
    """Extrae un tramo de 8 a 12 s de un audio o un video como toma del estilo. Sin permiso del dueño no importa nada;
    el permiso se guarda en el perfil la primera vez. El chequeo se encola como en las tomas grabadas."""
    _profile(slug)
    _style(body.style)
    if not body.consent:
        raise ApiError(422, 'consent_required')
    if not MIN_SPAN <= body.end - body.start <= MAX_SPAN:
        raise ApiError(422, 'invalid_span', low=MIN_SPAN, high=MAX_SPAN)
    with tempfile.TemporaryDirectory() as folder:
        span = Path(folder) / 'span.wav'
        try:
            ffmpeg.extract_wav(body.path, body.start, body.end, span)
        except (OSError, subprocess.CalledProcessError):
            raise ApiError(422, 'unreadable_media') from None
        take = profile_takes.save_take(slug, body.style, span.read_bytes())
    profiles.record_consent(slug, messages.t('voice.consent.import'))
    params = {'profile': slug, 'style': body.style, 'take': take, 'imported': True}  # spec 047: se transcribe
    job = queue.enqueue(conn, 'voice.check', params, request.app.state.services)
    return {'style': body.style, 'take': take, 'job': job}


@router.get('/voices/import/suggest')
def suggest_spans(job: int, conn: Annotated[sqlite3.Connection, Depends(get_conn)]) -> dict:
    """Los tramos de 8 a 12 s con habla continua de un `transcribe` terminado (spec 047, AC-5): para clonar una voz
    desde audio libre, sin leer el guion. 404 si el trabajo no existe; 409 si no terminó o no es una transcripción."""
    found = store.get(conn, job)
    if found is None:
        raise ApiError(404, 'job_not_found', job_id=job)
    words = Path(found['output_dir'] or '') / 'words.json'
    if found['kind'] != 'transcribe' or found['status'] != 'done' or not words.is_file():
        raise ApiError(409, 'source_not_done')
    return {'spans': span_suggest.suggest(json.loads(words.read_text(encoding='utf-8')))}


# Lo que deja elegir el diálogo de importar (el mismo filtro que el client en ImportReference.tsx).
MEDIA = {'.wav', '.mp3', '.flac', '.ogg', '.m4a', '.mp4', '.mov', '.mkv', '.webm'}


@router.get('/voices/import/peaks')
def import_peaks(path: str, n: int = Query(800, ge=1, le=5000)) -> dict:
    """La duración y `n` picos de un audio o video de origen, para marcar el tramo sobre su onda (D-4). Solo acepta un
    archivo existente con extensión de audio o video; lo que ffmpeg no lee responde 422 `unreadable_media`."""
    source = Path(path)
    if source.suffix.lower() not in MEDIA or not source.is_file():
        raise ApiError(422, 'unreadable_media')
    try:
        return {'duration': ffmpeg.probe_duration(source), 'peaks': ffmpeg.peaks(source, n)}
    except (subprocess.CalledProcessError, ValueError) as error:
        raise ApiError(422, 'unreadable_media') from error
