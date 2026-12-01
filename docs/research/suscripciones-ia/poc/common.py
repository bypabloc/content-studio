"""Lo común de las pruebas: correr un CLI aislado, medir el tiempo y el pedido real de una tarea del asistente.

El pedido es el de `subtitles_correct` (spec 021) con cinco cues mal transcritos y un glosario: el mismo texto que hoy
recibe llama-server, para comparar proveedores con la tarea que de verdad correría la app.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'server/src'))

from content_studio.llm import schema  # noqa: E402
from content_studio.llm.tasks import cues  # noqa: E402

OUT = ROOT / 'tmp/suscripciones-poc'
CUES = [
    {'id': 1, 'text': 'hoy les muestro content estudio la app para narrar videos'},
    {'id': 2, 'text': 'la musica de fondo sale de hart mula en unos cinco minutos'},
    {'id': 3, 'text': 'y la voz la genera kwen tres tts en la gpu'},
    {'id': 4, 'text': 'todo corre en local sin pagar una api'},
    {'id': 5, 'text': 'suscribete para mas videos'},
]
GLOSSARY = ['Content Studio', 'HeartMuLa', 'Qwen3-TTS']
SCHEMA = cues.SCHEMA
# La variante estricta que exigen los Structured Outputs de OpenAI: todo objeto cerrado y sin minLength
STRICT_SCHEMA = {
    'type': 'object',
    'properties': {
        'cues': {
            'type': 'array',
            'items': {
                'type': 'object',
                'properties': {'id': {'type': 'integer'}, 'text': {'type': 'string'}},
                'required': ['id', 'text'],
                'additionalProperties': False,
            },
        }
    },
    'required': ['cues'],
    'additionalProperties': False,
}
SYSTEM = 'Eres un corrector de subtítulos. Responde solo con el JSON pedido, sin texto adicional ni bloques de código.'


def task_prompt() -> str:
    """El mensaje de usuario de la tarea, igual al que arma `cues.message`."""
    glossary = '\n'.join(f'- {term}' for term in GLOSSARY)
    return cues.message('subtitles_correct', CUES, glossary=glossary)[0]['content']


def parse_json(text: str) -> dict | None:
    """El primer objeto JSON de la respuesta, aunque venga entre ```json ... ```."""
    match = re.search(r'\{.*\}', text or '', re.S)
    if not match:
        return None
    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError:
        return None


def grade(answer: dict | None) -> dict:
    """Valida contra el schema de la tarea, exige los cinco id y cuenta los términos del glosario corregidos."""
    if answer is None:
        return {'valid': False, 'problems': ['no JSON'], 'glossary_hits': 0}
    problems = schema.validate(answer, SCHEMA)
    if not problems:
        problems = cues.ids_check([cue['id'] for cue in CUES])(answer)
    text = ' '.join(item.get('text', '') for item in answer.get('cues', []) if isinstance(item, dict))
    return {'valid': not problems, 'problems': problems, 'glossary_hits': sum(term in text for term in GLOSSARY)}


def clean_env(**extra: str) -> dict:
    """El entorno sin las variables de una sesión de Claude Code o Codex que lanza esto (anidar cambia el modo)."""
    env = {k: v for k, v in os.environ.items() if not (k == 'CLAUDECODE' or k.startswith('CLAUDE_CODE_'))}
    return {**env, **extra}


def run(cmd: list[str], stdin: str | None = None, timeout: float = 240, env: dict | None = None) -> dict:
    """Corre `cmd` en una carpeta vacía (sin CLAUDE.md, AGENTS.md ni repo) y devuelve código, segundos y salida."""
    start = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix='cs-poc-') as cwd:
        try:
            done = subprocess.run(
                cmd,
                input=stdin,
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='replace',
                timeout=timeout,
                env=env or clean_env(),
                cwd=cwd,
            )
        except subprocess.TimeoutExpired:
            return {'code': None, 'secs': round(time.perf_counter() - start, 1), 'out': '', 'err': 'timeout'}
    secs = round(time.perf_counter() - start, 1)
    return {'code': done.returncode, 'secs': secs, 'out': done.stdout, 'err': done.stderr[-2000:]}
