"""Servicios de las tareas del asistente (spec 021, D-2; spec 042, D-7 y D-8): un trabajo `llm.<tarea>` por tarea.

Al encolar se resuelve el proveedor y el modelo del grupo de la tarea (`llm.provider.<grupo>`) y quedan en los
params. Con `local`, el recurso es gpu y el worker agrega `llm_url` y `llm_model` (el llama-server caliente); con un
proveedor de suscripción, el recurso es cpu: no carga nada en la GPU ni toma su candado.
"""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path
from types import SimpleNamespace

from content_studio.llm.providers import registry
from content_studio.llm.task_main import EXIT_CODES, TASKS

RESOURCE = 'gpu'
ERROR_CODES = {code: detail for detail, code in EXIT_CODES.items()}


def service(task: str) -> SimpleNamespace:
    """El servicio de una tarea: el proveedor por grupo, su validación, su recurso y el comando de task_main."""
    task_prepare = getattr(TASKS[task], 'prepare', None)  # las de subtítulos resuelven el proyecto

    def prepare(conn: sqlite3.Connection, params: dict) -> tuple[dict, str | None]:
        provider, model = registry.resolve(conn, task, params)
        resolved = {**params, 'provider': provider, **({'model': model} if model else {})}
        return task_prepare(conn, resolved) if task_prepare else (resolved, None)

    def validate(params: dict) -> list[dict]:
        provider = params.get('provider', registry.LOCAL)
        if provider not in registry.PROVIDERS:
            return [{'code': 'invalid_llm_provider', 'params': {'provider': provider}}]
        return TASKS[task].validate(params)

    def resource(params: dict) -> str:
        return RESOURCE if params.get('provider', registry.LOCAL) == registry.LOCAL else 'cpu'

    def build_command(params: dict, output_dir: Path) -> list[str]:
        command = [sys.executable, '-m', 'content_studio.llm.task_main', task, str(output_dir)]
        provider = params.get('provider', registry.LOCAL)
        if provider == registry.LOCAL:
            return [*command, '--url', params['llm_url'], '--model', params['llm_model']]
        return [*command, '--provider', provider, *(['--model', params['model']] if params.get('model') else [])]

    return SimpleNamespace(
        RESOURCE=RESOURCE,
        ERROR_CODES=ERROR_CODES,
        prepare=prepare,
        validate=validate,
        resource=resource,
        build_command=build_command,
    )
