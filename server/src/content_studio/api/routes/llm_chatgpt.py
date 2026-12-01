"""Rutas de Sign in with ChatGPT (spec 044, AC-6): iniciar sesión, su estado y cerrarla."""

from __future__ import annotations

import sqlite3
import urllib.error
from typing import Annotated

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel

from content_studio.api.deps import get_conn
from content_studio.api.errors import ApiError
from content_studio.common import dpapi
from content_studio.llm.chatgpt import login, oauth, store
from content_studio.llm.providers import registry
from content_studio.messages import negotiate, t

router = APIRouter()
Conn = Annotated[sqlite3.Connection, Depends(get_conn)]


class LoginStarted(BaseModel):
    """La URL que el client abre en el navegador."""

    auth_url: str


class ChatgptStatus(BaseModel):
    """El estado de la cuenta, sin tokens."""

    state: str
    email: str | None = None
    plan: str | None = None
    plan_usage: bool = False
    error: str | None = None


def _forget_status() -> None:
    """El estado de `/llm/providers` cambia con el login: sin caché."""
    registry._cache = None


@router.post('/llm/chatgpt/login', response_model=LoginStarted)
def start_login(request: Request) -> dict:
    """Abre el listener del callback y devuelve la URL de autorización."""
    if not dpapi.available():
        raise ApiError(503, 'chatgpt_unavailable')
    page = t('llm.chatgpt.callback_done', negotiate(request.headers.get('accept-language')))
    html = f'<!doctype html><meta charset="utf-8"><title>Content Studio</title><p>{page}</p>'  # i18n-ignore: HTML
    try:
        url = login.start(request.app.state.db_path, html, _forget_status)
    except login.LoginPending as error:
        raise ApiError(409, 'chatgpt_login_pending') from error
    except (urllib.error.URLError, OSError, ValueError) as error:
        raise ApiError(502, 'chatgpt_unreachable') from error
    return {'auth_url': url}


@router.get('/llm/chatgpt/status', response_model=ChatgptStatus)
def chatgpt_status(conn: Conn) -> dict:
    """`signed_out`, `pending`, `signed_in` o `expired`."""
    return login.status(conn)


@router.delete('/llm/chatgpt/login', response_model=ChatgptStatus)
def logout(conn: Conn) -> dict:
    """Cierra la sesión: revoca el refresh si se puede y borra los tokens."""
    login.cancel()
    try:
        oauth.logout(conn)
    except (urllib.error.URLError, OSError, ValueError):
        store.clear_tokens(conn)  # sin red: se borran igual; el refresh vence solo
    _forget_status()
    return login.status(conn)
