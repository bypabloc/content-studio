"""Lanzar el CLI oficial de un proveedor (spec 042, D-3 y D-4): aislado y con el prompt por stdin.

Cada pedido corre en una carpeta temporal vacía (sin CLAUDE.md, AGENTS.md ni repo que el CLI cargue), sin las
variables de una sesión de Claude Code que lo lance (anidar cambia su modo) y sin ventana. El texto del usuario va
siempre por stdin: el `.cmd` de npm pasa por cmd.exe y argv tiene tope de 32 767 caracteres en Windows.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile

from content_studio.llm.client import LlmError

TIMEOUT = 300.0


def clean_env(extra: dict[str, str] | None = None) -> dict[str, str]:
    """El entorno del server sin `CLAUDECODE` ni `CLAUDE_CODE_*`, más `extra`."""
    env = {k: v for k, v in os.environ.items() if not (k == 'CLAUDECODE' or k.startswith('CLAUDE_CODE_'))}
    return {**env, **(extra or {})}


def which(name: str) -> str | None:
    """La ruta de `name` en el PATH, o None."""
    return shutil.which(name)


def run(
    cmd: list[str], stdin: str, timeout: float = TIMEOUT, env: dict[str, str] | None = None
) -> subprocess.CompletedProcess[str]:
    """Corre `cmd` aislado; un ejecutable ausente es `llm_provider_missing` y pasar `timeout`, `llm_timeout`."""
    with tempfile.TemporaryDirectory(prefix='cs-llm-', ignore_cleanup_errors=True) as cwd:
        try:
            return subprocess.run(
                cmd,
                input=stdin,
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='replace',
                timeout=timeout,
                env=clean_env(env),
                cwd=cwd,
                check=False,
                creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0),
            )
        except FileNotFoundError as error:
            raise LlmError('llm_provider_missing') from error
        except subprocess.TimeoutExpired as error:
            raise LlmError('llm_timeout') from error
