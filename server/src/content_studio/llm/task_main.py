"""Proceso de una tarea del asistente (spec 021, D-2): `python -m content_studio.llm.task_main <tarea> <carpeta>`.

Lee `params.json` de la carpeta del trabajo, pregunta al proveedor (spec 042: el llama-server que el worker dejó
en `--url`, o un CLI con la suscripción del usuario con `--provider`) y escribe `result.json`. Un error del modelo
sale con su código (EXIT_CODES) y el código en stderr.
"""

from __future__ import annotations

import argparse
import functools
import json
import sys
from collections.abc import Callable
from pathlib import Path

from content_studio.common import progress
from content_studio.llm import client, models
from content_studio.llm.providers import registry
from content_studio.llm.tasks import (
    chat,
    job_diagnose,
    library_tags,
    motion_props,
    music_caption,
    publish,
    script_audit,
    script_draft,
    script_review,
    subtitles_correct,
    subtitles_keywords,
    subtitles_translate,
)

TASKS = {
    'script_review': script_review,
    'music_caption': music_caption,
    'subtitles_translate': subtitles_translate,
    'subtitles_correct': subtitles_correct,
    'subtitles_keywords': subtitles_keywords,
    'publish': publish,
    'script_audit': script_audit,
    'job_diagnose': job_diagnose,
    'script_draft': script_draft,
    'motion_props': motion_props,
    'library_tags': library_tags,
    'chat': chat,
}
EXIT_CODES = {
    'llm_invalid_output': 30,
    'llm_timeout': 31,
    'llm_unavailable': 32,
    'llm_not_installed': 33,
    'llm_provider_missing': 34,
    'llm_not_logged_in': 35,
    'llm_quota_exceeded': 36,
    'llm_provider_failed': 37,
    'llm_not_eligible': 38,
}


def _ask(args: argparse.Namespace) -> Callable[..., dict]:
    """La función `ask(messages, rule, check)` que reciben las tareas, para el proveedor elegido."""
    if args.provider == registry.LOCAL:
        spec = models.MODELS[args.model]
        chat = functools.partial(client.chat, args.url, sampling=spec.sampling, extra=spec.extra)
        return lambda messages, rule, check=None: chat(messages, rule, check=check)
    provider = registry.create(args.provider)
    return lambda messages, rule, check=None: client.ask(provider.send, messages, rule, check, args.model)


def main(argv: list[str] | None = None) -> int:
    """Corre la tarea y deja su resultado en la carpeta del trabajo."""
    ap = argparse.ArgumentParser(prog='task_main')
    ap.add_argument('task', choices=sorted(TASKS))
    ap.add_argument('out_dir', type=Path)
    ap.add_argument('--provider', default=registry.LOCAL, choices=sorted(registry.PROVIDERS))
    ap.add_argument('--url', help='llama-server URL (local provider)')
    ap.add_argument('--model', help='local: a model of the catalog; others: the CLI model (default: its own)')
    args = ap.parse_args(argv)
    if args.provider == registry.LOCAL and (not args.url or args.model not in models.MODELS):
        ap.error('the local provider needs --url and --model from the catalog')
    params = json.loads((args.out_dir / 'params.json').read_text(encoding='utf-8'))
    progress.emit(0.1, 'asking the assistant')
    try:
        result = TASKS[args.task].run(params, _ask(args))
    except client.LlmError as error:
        print(error.code, *error.problems, sep='\n', file=sys.stderr)  # el log del trabajo dice qué falló
        return EXIT_CODES[error.code]
    (args.out_dir / 'result.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    finish = getattr(TASKS[args.task], 'finish', None)
    if finish is not None:  # publicar deja además publish.json y su ruta en la biblioteca
        finish(params, args.out_dir, result)
    progress.emit(1, 'done')
    return 0


if __name__ == '__main__':
    sys.exit(main())
