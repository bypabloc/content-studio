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
from content_studio.messages import negotiate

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


class ChatgptAccount(BaseModel):
    """Una cuenta de ChatGPT guardada (spec 058): sin tokens."""

    subject: str
    email: str | None = None
    plan: str | None = None
    state: str | None = None
    active: bool


@router.post('/llm/chatgpt/login', response_model=LoginStarted)
def start_login(request: Request, new_account: bool = False) -> dict:
    """Abre el listener del callback y devuelve la URL de autorización; `new_account` para sumar otra cuenta."""
    if not dpapi.available():
        raise ApiError(503, 'chatgpt_unavailable')
    try:
        locale = negotiate(request.headers.get('accept-language'))
        url = login.start(request.app.state.db_path, locale, _forget_status, new_account=new_account)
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


@router.get('/llm/chatgpt/accounts', response_model=list[ChatgptAccount])
def accounts(conn: Conn) -> list[dict]:
    """La cuenta activa y las guardadas (spec 058, AC-4)."""
    return store.accounts(conn) if dpapi.available() else []


@router.post('/llm/chatgpt/accounts/{subject}/activate', response_model=list[ChatgptAccount])
def activate(subject: str, conn: Conn) -> list[dict]:
    """Usa una cuenta guardada para todas las tareas; la activa queda guardada."""
    try:
        store.switch(conn, subject)
    except LookupError as error:
        raise ApiError(404, 'chatgpt_account_not_found') from error
    _forget_status()
    return store.accounts(conn)


@router.delete('/llm/chatgpt/accounts/{subject}', response_model=list[ChatgptAccount])
def forget(subject: str, conn: Conn) -> list[dict]:
    """Borra una cuenta guardada; la activa se cierra con `DELETE /llm/chatgpt/login`."""
    if not store.forget(conn, subject):
        raise ApiError(404, 'chatgpt_account_not_found')
    return store.accounts(conn)
