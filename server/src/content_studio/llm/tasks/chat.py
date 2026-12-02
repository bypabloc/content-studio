"""Un turno del chat del asistente (spec 057, D-1 a D-5): la respuesta y, si hace falta, acciones propuestas.

`prepare` lee la conversación, resuelve su contexto (un trabajo, un ítem de la biblioteca o un texto) y recorta el
historial a los últimos 20 mensajes y 24 000 caracteres. Las acciones van en la respuesta JSON (no por function calling,
así sirven los cinco proveedores) y `check` las prueba con `mcp_server.tools.build_job`: una acción inválida hace
reintentar con el error. Nada se encola aquí: el usuario ejecuta cada acción desde la conversación.
"""

from __future__ import annotations

import json
import sqlite3
from collections.abc import Callable
from contextlib import closing
from pathlib import Path

from content_studio import paths
from content_studio.db import chats, connection
from content_studio.llm import prompts
from content_studio.llm.tasks import job_diagnose, library_tags
from content_studio.mcp_server import catalog, tools

ACTION_TOOLS = (
    'studio_narrate',
    'studio_make_music',
    'studio_transcribe',
    'studio_clean_silences',
    'studio_convert_media',
    'studio_render_motion',
)
MAX_MESSAGES = 20
MAX_CHARS = 24_000
SCHEMA = {
    'type': 'object',
    'properties': {
        'reply': {'type': 'string', 'minLength': 1, 'maxLength': 4000},
        'actions': {
            'type': 'array',
            'maxItems': 3,
            'items': {
                'type': 'object',
                'properties': {
                    'tool': {'type': 'string', 'enum': list(ACTION_TOOLS)},
                    'arguments': {'type': 'string', 'minLength': 2},
                },
                'required': ['tool', 'arguments'],
            },
        },
    },
    'required': ['reply', 'actions'],
}
Ask = Callable[..., dict]


def trim(messages: list[dict]) -> list[dict]:
    """Los últimos 20 mensajes que caben en 24 000 caracteres (el último siempre va), solo con rol y texto."""
    kept: list[dict] = []
    size = 0
    for message in reversed(messages[-MAX_MESSAGES:]):
        size += len(message['content'])
        if kept and size > MAX_CHARS:
            break
        kept.append({'role': message['role'], 'content': message['content']})
    return kept[::-1]


def resolve_context(conn: sqlite3.Connection, context: dict | None) -> dict | None:
    """El contexto de la conversación con sus datos de ahora: el trabajo, el ítem o el texto."""
    if not context:
        return None
    if context.get('kind') == 'job':
        return {'kind': 'job', 'job': job_diagnose.context(conn, int(context.get('job_id') or 0))}
    if context.get('kind') == 'item':
        return {'kind': 'item', 'item': library_tags.item_context(conn, int(context.get('item_id') or 0))}
    return {'kind': 'text', 'text': str(context.get('text') or '')[:MAX_CHARS]}


def prepare(conn: sqlite3.Connection, params: dict) -> tuple[dict, None]:
    """Agrega el historial recortado y el contexto resuelto de la conversación."""
    chat_id = params.get('chat_id')
    chat = chats.get(conn, chat_id) if isinstance(chat_id, int) else None
    if chat is None:
        return {**params, 'history': None}, None
    return {**params, 'history': trim(chat['messages']), 'context': resolve_context(conn, chat['context'])}, None


def validate(params: dict) -> list[dict]:
    """La conversación existe y su último mensaje es del usuario."""
    history = params.get('history')
    if history is None:
        return [{'code': 'chat_not_found', 'params': {'chat_id': params.get('chat_id')}}]
    if not history or history[-1]['role'] != 'user':
        return [{'code': 'invalid_text', 'params': {}}]
    return []


def check(answer: dict) -> list[str]:
    """Cada acción tiene argumentos JSON que `build_job` acepta (rutas que existen, estilo, tipo)."""
    found = []
    for index, action in enumerate(answer['actions']):
        try:
            arguments = json.loads(action['arguments'])
            if not isinstance(arguments, dict):
                raise ValueError('not an object')
            tools.build_job(action['tool'], arguments)
        except ValueError as error:
            found.append(f'$.actions[{index}].arguments: not a JSON object ({error})')
        except tools.ToolError as error:
            found.append(f'$.actions[{index}]: {error.code} {json.dumps(error.params, ensure_ascii=False)}')
    return found


def tool_guide() -> str:
    """Las herramientas que el asistente puede proponer, con su descripción y sus argumentos."""
    lines = []
    for tool in catalog.TOOLS:
        if tool.name in ACTION_TOOLS:
            arguments = json.dumps(tool.input_schema.get('properties', {}), ensure_ascii=False)
            lines.append(f'- {tool.name}: {tool.description} Arguments: {arguments}')
    return '\n'.join(lines)


def run(params: dict, ask: Ask) -> dict:
    """La respuesta y las acciones con sus argumentos ya leídos."""
    context = params.get('context')
    system = prompts.render(
        'chat',
        tools=tool_guide(),
        context=json.dumps(context, ensure_ascii=False, indent=1) if context else '(ninguno)',
    )
    answer = ask([{'role': 'system', 'content': system}, *params['history']], SCHEMA, check=check)
    actions = [{'tool': a['tool'], 'arguments': json.loads(a['arguments'])} for a in answer['actions']]
    return {'reply': answer['reply'].strip(), 'actions': actions}


def finish(params: dict, out_dir: Path, result: dict) -> None:  # noqa: ARG001
    """Guarda la respuesta en la conversación, con cada acción como propuesta."""
    actions = [{**action, 'status': 'proposed'} for action in result['actions']]
    with closing(connection.connect(paths.db_path())) as conn:
        chats.append(conn, params['chat_id'], {'role': 'assistant', 'content': result['reply'], 'actions': actions})
