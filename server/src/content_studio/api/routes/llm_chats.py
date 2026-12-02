"""Rutas del chat del asistente (spec 057, AC-4): conversaciones, mensajes y acciones propuestas.

Un mensaje del usuario encola `llm.chat` (la respuesta la agrega la tarea al terminar). Una acción propuesta solo se
encola con `POST /llm/chats/{id}/actions`, con el mismo armado que el MCP (`mcp_server.tools.build_job`).
"""

from __future__ import annotations

import sqlite3
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Path, Request
from pydantic import BaseModel

from content_studio.api.deps import get_conn
from content_studio.api.errors import ApiError
from content_studio.api.schemas import Job
from content_studio.db import chats
from content_studio.db import jobs as job_store
from content_studio.jobs import queue
from content_studio.mcp_server import tools

router = APIRouter()
Conn = Annotated[sqlite3.Connection, Depends(get_conn)]
ChatId = Annotated[int, Path(ge=1, le=2**63 - 1)]
MAX_MESSAGE = 8000
CONTEXT_KEYS = {'text': 'text', 'job': 'job_id', 'item': 'item_id'}


class ChatSummary(BaseModel):
    """Una conversación en la lista."""

    id: int
    title: str
    updated_at: str


class ChatAction(BaseModel):
    """Una acción propuesta: la herramienta, sus argumentos y si ya se encoló."""

    tool: str
    arguments: dict[str, Any]
    status: str
    job_id: int | None = None


class ChatMessage(BaseModel):
    """Un mensaje del usuario o del asistente."""

    role: str
    content: str
    at: str
    actions: list[ChatAction] = []


class Chat(BaseModel):
    """Una conversación con su contexto y sus mensajes."""

    id: int
    title: str
    context: dict[str, Any] | None
    messages: list[ChatMessage]
    created_at: str
    updated_at: str


class NewChat(BaseModel):
    """Título (opcional: sale del primer mensaje) y contexto: `{kind: text|job|item, ...}`."""

    title: str = ''
    context: dict[str, Any] | None = None


class NewMessage(BaseModel):
    """El texto del usuario."""

    content: str


class RunAction(BaseModel):
    """Qué acción ejecutar: el índice del mensaje y el de la acción."""

    message: int
    action: int


class ChatTurn(BaseModel):
    """La conversación y el trabajo que encoló el pedido."""

    chat: Chat
    job: Job


def _found(conn: sqlite3.Connection, chat_id: int) -> dict:
    chat = chats.get(conn, chat_id)
    if chat is None:
        raise ApiError(404, 'chat_not_found', chat_id=chat_id)
    return chat


def _context(context: dict[str, Any] | None) -> dict[str, Any] | None:
    if not context:
        return None
    key = CONTEXT_KEYS.get(str(context.get('kind')))
    value = context.get(key) if key else None
    valid = isinstance(value, str) and value.strip() if key == 'text' else isinstance(value, int)
    if key is None or not valid:
        raise ApiError(422, 'invalid_chat_context')
    return {'kind': context['kind'], key: value}


def _enqueue(request: Request, conn: sqlite3.Connection, kind: str, params: dict) -> dict:
    try:
        job_id = queue.enqueue(conn, kind, params, request.app.state.services)
    except queue.InvalidJob as error:
        first = error.errors[0]
        raise ApiError(422, first['code'], extra={'errors': error.errors}, **first['params']) from error
    return job_store.get(conn, job_id) or {}


@router.get('/llm/chats', response_model=list[ChatSummary])
def list_chats(conn: Conn) -> list[dict]:
    """Las conversaciones, la más reciente primero."""
    return chats.list_chats(conn)


@router.post('/llm/chats', status_code=201, response_model=Chat)
def create_chat(body: NewChat, conn: Conn) -> dict:
    """Crea una conversación, con un trabajo, un ítem o un texto como contexto si se pide."""
    return _found(conn, chats.create(conn, body.title, _context(body.context)))


@router.get('/llm/chats/{chat_id}', response_model=Chat)
def get_chat(chat_id: ChatId, conn: Conn) -> dict:
    """La conversación con sus mensajes."""
    return _found(conn, chat_id)


@router.delete('/llm/chats/{chat_id}', status_code=204)
def delete_chat(chat_id: ChatId, conn: Conn) -> None:
    """Borra la conversación."""
    if not chats.delete(conn, chat_id):
        raise ApiError(404, 'chat_not_found', chat_id=chat_id)


@router.post('/llm/chats/{chat_id}/messages', status_code=201, response_model=ChatTurn)
def send_message(chat_id: ChatId, body: NewMessage, request: Request, conn: Conn) -> dict:
    """Guarda el mensaje del usuario y encola el turno del asistente."""
    _found(conn, chat_id)
    if not body.content.strip() or len(body.content) > MAX_MESSAGE:
        raise ApiError(422, 'invalid_text')
    chats.append(conn, chat_id, {'role': 'user', 'content': body.content.strip()})
    job = _enqueue(request, conn, 'llm.chat', {'chat_id': chat_id})
    return {'chat': _found(conn, chat_id), 'job': job}


@router.post('/llm/chats/{chat_id}/actions', status_code=201, response_model=ChatTurn)
def run_action(chat_id: ChatId, body: RunAction, request: Request, conn: Conn) -> dict:
    """Encola una acción propuesta; 409 si ya se encoló, 422 si sus argumentos ya no sirven."""
    chat = _found(conn, chat_id)
    try:
        action = chat['messages'][body.message]['actions'][body.action] if min(body.message, body.action) >= 0 else None
    except (IndexError, KeyError):
        action = None
    if action is None:
        raise ApiError(404, 'chat_action_not_found')
    if action.get('status') != 'proposed':
        raise ApiError(409, 'chat_action_done')
    try:
        kind, params = tools.build_job(action['tool'], action['arguments'])
    except tools.ToolError as error:
        raise ApiError(422, error.code, **error.params) from error
    job = _enqueue(request, conn, kind, params)
    updated = chats.update_action(conn, chat_id, body.message, body.action, status='queued', job_id=job['id'])
    return {'chat': updated, 'job': job}
