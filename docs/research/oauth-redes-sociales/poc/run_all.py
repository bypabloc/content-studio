"""Corre las pruebas de concepto y escribe un JSON por escenario; exit 1 si alguna falla.

Uso, desde la raíz: `uv run python docs/research/oauth-redes-sociales/poc/run_all.py`
"""

from __future__ import annotations

import json
import os
import secrets
import sys
import time
from urllib.error import HTTPError
from urllib.request import urlopen

import loopback
import mock_provider
import token_store
import uploads
from pkce import challenge

MB = uploads.MB


def browser(url: str) -> None:
    """Hace de navegador del sistema: GET a /authorize y sigue el 302 hasta el loopback."""
    with urlopen(url, timeout=10) as resp:
        resp.read()


def check(name: str, ok: bool, detail: object) -> dict:
    """Un resultado con su veredicto."""
    return {'scenario': name, 'ok': bool(ok), 'detail': detail}


def oauth(base: str) -> list[dict]:
    """Loopback + PKCE, redirect ajeno, refresh con rotación y reuso de un refresh viejo."""
    out = []
    status, tokens = loopback.authorize(base, 'desktop-app', 'upload', browser)
    out.append(check('authorize_loopback_pkce', status == 200 and 'refresh_token' in tokens, status))
    try:
        urlopen(f'{base}/authorize?client_id=desktop-app&redirect_uri=http://evil.example/callback', timeout=5)
        bad = 200
    except HTTPError as err:
        bad = err.code
    out.append(check('redirect_ajeno_rechazado', bad == 400, bad))
    status, rotated = loopback.refresh(base, 'desktop-app', tokens['refresh_token'])
    out.append(check('refresh_rota', status == 200 and rotated['refresh_token'] != tokens['refresh_token'], status))
    status, reused = loopback.refresh(base, 'desktop-app', tokens['refresh_token'])
    out.append(check('refresh_viejo_revoca_familia', status == 400, reused))
    status, after = loopback.refresh(base, 'desktop-app', rotated['refresh_token'])
    out.append(check('familia_revocada_pide_login', status == 400, after))
    return out, rotated['access_token']


def uploads_poc(base: str, state: mock_provider.State, token: str) -> list[dict]:
    """Reanudable con un 503 en medio, por partes de X, contenedor de Instagram y reglas de chunks de TikTok."""
    data = secrets.token_bytes(3 * MB + 12345)
    state.fail_next_chunk = False
    clean = uploads.resumable(base, token, data, 1 * MB)
    state.fail_next_chunk = True
    resumed = uploads.resumable(base, token, data, 1 * MB)
    out = [
        check('youtube_reanudable', clean['status'] == 201 and clean['bytes'] == len(data), clean),
        check('youtube_reanuda_tras_503', resumed['status'] == 201 and resumed['retries'] == 1, resumed),
    ]
    x = uploads.x_chunked(base, token, data, 1 * MB)
    out.append(check('x_initialize_append_finalize', x['state'] == 'succeeded', x))
    ig = uploads.container(base, token, 'https://example.invalid/reel.mp4')
    out.append(check('instagram_contenedor', ig['early_publish'] == 400 and ig['status'] == 200, ig))
    plans = {size: uploads.tiktok_chunks(size * MB) for size in (3, 25, 300, 4000)}
    out.append(check('tiktok_plan_de_chunks', plans[25] == (10 * MB, 2), {k: list(v) for k, v in plans.items()}))
    return out


def rate_limit(base: str) -> dict:
    """Un 429 con Retry-After se respeta y el segundo intento pasa."""
    tries, start = 0, time.monotonic()
    while True:
        tries += 1
        try:
            with urlopen(f'{base}/quota', timeout=5) as resp:
                return check(
                    'retry_after_429',
                    resp.status == 200 and tries == 2,
                    {'tries': tries, 'waited_s': round(time.monotonic() - start, 2)},
                )
        except HTTPError as err:
            if err.code != 429 or tries > 3:
                return check('retry_after_429', False, err.code)
            time.sleep(float(err.headers.get('Retry-After', '1')))


def windows_store() -> list[dict]:
    """Administrador de credenciales y DPAPI reales; se saltan fuera de Windows."""
    if not token_store.available():
        return [check('credman', True, 'skipped: no es Windows')]
    target = f'content-studio/poc/{os.getpid()}'
    payload = json.dumps({'access_token': 'a' * 400, 'refresh_token': 'r' * 400, 'expires_at': 0}).encode()
    out = [check('credman_guarda', token_store.save(target, payload) == 0, len(payload))]
    out.append(check('credman_lee', token_store.load(target) == payload, 'igual'))
    out.append(check('credman_borra', token_store.delete(target) and token_store.load(target) is None, 'borrado'))
    big = token_store.save(target + '/big', b'x' * (token_store.MAX_BLOB + 1))
    out.append(check('credman_tope_2560', big != 0, {'bytes': token_store.MAX_BLOB + 1, 'win_error': big}))
    token_store.delete(target + '/big')
    blob = secrets.token_bytes(20_000)
    sealed = token_store.protect(blob)
    out.append(check('dpapi_ida_y_vuelta', token_store.unprotect(sealed) == blob and sealed != blob, len(sealed)))
    return out


def main() -> int:
    """Corre todo y escribe tmp/oauth-poc/report.json desde la raíz del checkout."""
    server, state, base = mock_provider.start()
    try:
        results, token = oauth(base)
        results += uploads_poc(base, state, token)
        results.append(rate_limit(base))
        results += windows_store()
        assert challenge('dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk') == 'E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM'
        results.insert(0, check('pkce_vector_rfc7636', True, 'apéndice B'))
    finally:
        server.shutdown()
    os.makedirs('tmp/oauth-poc', exist_ok=True)
    with open('tmp/oauth-poc/report.json', 'w', encoding='utf-8') as fh:
        json.dump(results, fh, ensure_ascii=False, indent=2)
    for r in results:
        print(('PASS ' if r['ok'] else 'FAIL ') + r['scenario'], file=sys.stderr)
    print(json.dumps({'passed': sum(r['ok'] for r in results), 'total': len(results)}))
    return 0 if all(r['ok'] for r in results) else 1


if __name__ == '__main__':
    sys.exit(main())
