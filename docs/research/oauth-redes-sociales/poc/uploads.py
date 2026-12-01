"""Clientes de subida: reanudable (YouTube), por partes (X y TikTok) y contenedor con estado (Instagram y Threads)."""

from __future__ import annotations

import json
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen

MB = 1024 * 1024


def call(method: str, url: str, token: str, body: bytes | None = None, headers: dict | None = None) -> tuple:
    """(status, cabeceras, json) de una petición con Bearer; los 3xx y 4xx no lanzan."""
    req = Request(url, data=body, method=method)
    req.add_header('Authorization', f'Bearer {token}')
    for key, value in (headers or {}).items():
        req.add_header(key, value)
    try:
        with urlopen(req, timeout=10) as resp:
            return resp.status, dict(resp.headers), json.loads(resp.read() or b'{}')
    except HTTPError as err:
        return err.code, dict(err.headers), json.loads(err.read() or b'{}')


def received(headers: dict) -> int:
    """Bytes confirmados por la cabecera Range de un 308 ('bytes=0-999' → 1000; sin Range → 0).

    >>> received({'Range': 'bytes=0-999'})
    1000
    >>> received({})
    0
    """
    rng = headers.get('Range')
    return int(rng.rsplit('-', 1)[1]) + 1 if rng else 0


def resumable(base: str, token: str, data: bytes, chunk: int) -> dict:
    """Protocolo reanudable de YouTube: POST abre la sesión, PUT por trozos múltiplos de 256 KiB.

    Ante un 5xx consulta el estado con Content-Range 'bytes */total' y sigue desde lo confirmado.
    """
    assert chunk % (256 * 1024) == 0, 'YouTube exige trozos múltiplos de 256 KiB'
    total = len(data)
    status, headers, _ = call('POST', f'{base}/upload/videos', token, b'{}', {'X-Upload-Content-Length': str(total)})
    session = base + headers['Location']
    offset, retries = 0, 0
    while True:
        piece = data[offset : offset + chunk]
        span = f'bytes {offset}-{offset + len(piece) - 1}/{total}'
        status, headers, body = call('PUT', session, token, piece, {'Content-Range': span})
        if status in (200, 201):
            return {'status': status, 'retries': retries, **body}
        if status == 308:
            offset = received(headers)
            continue
        if status >= 500 and retries < 5:
            retries += 1
            time.sleep(min(2**retries, 32) / 100)  # backoff exponencial (escalado para la PoC)
            status, headers, _ = call('PUT', session, token, b'', {'Content-Range': f'bytes */{total}'})
            offset = received(headers)
            continue
        return {'status': status, 'retries': retries, **body}


def tiktok_chunks(size: int, chunk: int = 10 * MB) -> tuple[int, int]:
    """(chunk_size, total_chunk_count) para FILE_UPLOAD de TikTok.

    Reglas de la documentación de Content Posting: trozos de 5 a 64 MB, el último puede llegar a 128 MB (absorbe el
    resto), menos de 5 MB va en un solo trozo, y como máximo 1000 trozos.

    >>> tiktok_chunks(3 * MB)
    (3145728, 1)
    >>> tiktok_chunks(25 * MB)
    (10485760, 2)
    >>> tiktok_chunks(64 * MB, 64 * MB)
    (67108864, 1)
    """
    if size < 5 * MB:
        return size, 1
    chunk = max(5 * MB, min(chunk, 64 * MB))
    count = max(1, size // chunk)
    assert count <= 1000 and size - chunk * (count - 1) <= 128 * MB
    return chunk, count


def x_chunked(base: str, token: str, data: bytes, segment: int = 4 * MB) -> dict:
    """X API v2: initialize, append por segmentos (índice 0..n), finalize y status hasta succeeded."""
    init = json.dumps({'total_bytes': len(data), 'media_type': 'video/mp4', 'media_category': 'tweet_video'})
    _, _, body = call(
        'POST', f'{base}/2/media/upload/initialize', token, init.encode(), {'Content-Type': 'application/json'}
    )
    mid = body['data']['id']
    for index, start in enumerate(range(0, len(data), segment)):
        call(
            'POST',
            f'{base}/2/media/upload/{mid}/append',
            token,
            data[start : start + segment],
            {'X-Segment-Index': str(index)},
        )
    status, _, body = call('POST', f'{base}/2/media/upload/{mid}/finalize', token, b'')
    polls = 0
    while status == 200 and body['data']['processing_info']['state'] not in ('succeeded', 'failed'):
        polls += 1
        _, _, body = call('GET', f'{base}/2/media/upload?command=STATUS&media_id={mid}', token)
    return {'id': mid, 'polls': polls, 'state': body.get('data', {}).get('processing_info', {}).get('state')}


def container(base: str, token: str, video_url: str) -> dict:
    """Instagram y Threads: crear el contenedor, sondear status_code y recién entonces media_publish."""
    form = {'Content-Type': 'application/x-www-form-urlencoded'}
    _, _, body = call('POST', f'{base}/media', token, f'media_type=REELS&video_url={video_url}'.encode(), form)
    cid = body['id']
    early, _, _ = call('POST', f'{base}/media_publish', token, f'creation_id={cid}'.encode(), form)
    polls, state = 0, 'IN_PROGRESS'
    while state == 'IN_PROGRESS':
        polls += 1
        _, _, body = call('GET', f'{base}/container/{cid}', token)
        state = body['status_code']
    status, _, body = call('POST', f'{base}/media_publish', token, f'creation_id={cid}'.encode(), form)
    return {'early_publish': early, 'polls': polls, 'status': status, **body}
