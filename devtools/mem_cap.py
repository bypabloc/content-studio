"""Tope de RAM de las pruebas de devtools (spec 041): `test-runner` y `app-check` corren dentro de un Job Object de
Windows con `JobMemoryLimit`, así la suma de todos sus procesos (pytest, vitest, Playwright, Chromium, bun) no pasa del
tope. Al pasarlo, Windows niega la memoria nueva: falla la prueba que la pidió, no el equipo. Adaptado del `mem-cap` de
tilinela (`systemd-run` con `MemoryMax`).

El tope es 8 GB por defecto y como máximo; `--mem-cap=<GB>` solo lo baja. Subirlo lo autoriza el usuario.
Fuera de Windows no aplica el tope (la CI de Linux corre sin él).
"""

from __future__ import annotations

import ctypes
import os
import sys
from collections.abc import Callable
from ctypes import wintypes

CAP_GB = 8
FLAG = '--mem-cap'
CAPPED_ENV = 'CS_MEM_CAPPED'
WORKERS_ENV = 'CS_TEST_WORKERS'
RESERVE_MB = 2048  # para el sistema, el runner y el server de vite o de la API
WORKER_MB = 1024  # un worker de vitest con jsdom y cobertura, o un Chromium de Playwright
MAX_WORKERS = 6  # vite.config.ts: con más, jsdom pasa del margen de espera (WARNING 008-workers-vitest)
MARGIN_MB = 64  # el pico de un job no llega justo al límite: lo que queda por debajo de esto cuenta como tope
GB = 1024**3


def parse(argv: list[str]) -> tuple[int, list[str]]:
    """Saca `--mem-cap` de los argumentos: (tope en GB, resto). Sin flag, `CAP_GB`; ValueError si no es de 1 a 8."""
    rest: list[str] = []
    raw: str | None = None
    items = iter(argv)
    for arg in items:
        if arg != FLAG and not arg.startswith(FLAG + '='):
            rest.append(arg)
            continue
        if raw is not None:
            raise ValueError(f'{FLAG} was given more than once.')
        raw = next(items, '') if arg == FLAG else arg[len(FLAG) + 1 :]
    if raw is None:
        return CAP_GB, rest
    if not raw.isdigit() or int(raw) < 1:
        raise ValueError(f'{FLAG} must be an integer from 1 to {CAP_GB} (GB); got "{raw}".')
    if int(raw) > CAP_GB:
        raise ValueError(f'{FLAG}={raw} is over the {CAP_GB} GB cap. Ask the user to authorize a higher cap first.')
    return int(raw), rest


def workers(cap_gb: int, cores: int) -> int:
    """Workers de vitest y Playwright que caben en el tope: 1 GB cada uno tras la reserva, la mitad de las CPU y 6."""
    by_ram = (cap_gb * 1024 - RESERVE_MB) // WORKER_MB
    return max(1, min(by_ram, cores // 2, MAX_WORKERS))


class _Basic(ctypes.Structure):
    _fields_ = [
        ('PerProcessUserTimeLimit', ctypes.c_int64),
        ('PerJobUserTimeLimit', ctypes.c_int64),
        ('LimitFlags', wintypes.DWORD),
        ('MinimumWorkingSetSize', ctypes.c_size_t),
        ('MaximumWorkingSetSize', ctypes.c_size_t),
        ('ActiveProcessLimit', wintypes.DWORD),
        ('Affinity', ctypes.c_size_t),
        ('PriorityClass', wintypes.DWORD),
        ('SchedulingClass', wintypes.DWORD),
    ]


class _Extended(ctypes.Structure):
    _fields_ = [
        ('BasicLimitInformation', _Basic),
        ('IoInfo', ctypes.c_uint64 * 6),
        ('ProcessMemoryLimit', ctypes.c_size_t),
        ('JobMemoryLimit', ctypes.c_size_t),
        ('PeakProcessMemoryUsed', ctypes.c_size_t),
        ('PeakJobMemoryUsed', ctypes.c_size_t),
    ]


_EXTENDED_INFO = 9  # JobObjectExtendedLimitInformation
_LIMIT_JOB_MEMORY = 0x200  # JOB_OBJECT_LIMIT_JOB_MEMORY


def _kernel32():  # noqa: ANN202 - WinDLL solo existe en Windows
    kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
    kernel32.CreateJobObjectW.restype = wintypes.HANDLE
    kernel32.GetCurrentProcess.restype = wintypes.HANDLE
    kernel32.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
    kernel32.QueryInformationJobObject.argtypes = [
        wintypes.HANDLE,
        ctypes.c_int,
        ctypes.c_void_p,
        wintypes.DWORD,
        ctypes.c_void_p,
    ]
    kernel32.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
    return kernel32


def _check(ok: int, what: str) -> None:
    if not ok:
        raise OSError(f'{what} failed: {ctypes.WinError(ctypes.get_last_error())}')


def new_job(cap_gb: int) -> int:
    """Un Job Object con `JobMemoryLimit` de `cap_gb`, sin procesos todavía. Devuelve su handle."""
    kernel32 = _kernel32()
    job = kernel32.CreateJobObjectW(None, None)
    _check(job, 'CreateJobObjectW')
    info = _Extended()
    info.BasicLimitInformation.LimitFlags = _LIMIT_JOB_MEMORY
    info.JobMemoryLimit = cap_gb * GB
    _check(
        kernel32.SetInformationJobObject(job, _EXTENDED_INFO, ctypes.byref(info), ctypes.sizeof(info)),
        'SetInformationJobObject',
    )
    return job


def apply(cap_gb: int) -> int:
    """Mete este proceso en un job nuevo con el tope: los hijos que lance después heredan el job y suman al tope."""
    job = new_job(cap_gb)
    _check(_kernel32().AssignProcessToJobObject(job, _kernel32().GetCurrentProcess()), 'AssignProcessToJobObject')
    return job


def reached(job: int, cap_gb: int) -> bool:
    """¿El pico de memoria del job llegó al tope (con `MARGIN_MB` de margen)?"""
    info = _Extended()
    ok = _kernel32().QueryInformationJobObject(job, _EXTENDED_INFO, ctypes.byref(info), ctypes.sizeof(info), None)
    _check(ok, 'QueryInformationJobObject')
    return info.PeakJobMemoryUsed >= cap_gb * GB - MARGIN_MB * 1024 * 1024


def run(command: Callable[[list[str]], int], argv: list[str]) -> int:
    """Corre `command(argv)` con el tope: exporta los workers, y si el job llegó al tope avisa y sale con 1."""
    if os.environ.get(CAPPED_ENV) == '1':  # un devtools dentro de otro: ya está en el job
        return command(argv)
    try:
        cap_gb, rest = parse(argv)
    except ValueError as error:
        sys.stderr.write(f'{error}\n')
        return 2
    try:
        job = apply(cap_gb) if sys.platform == 'win32' else None
    except OSError as error:
        sys.stderr.write(f'Could not apply the RAM cap of {cap_gb} GB: {error}\n')
        return 2
    count = workers(cap_gb, os.cpu_count() or 2)
    os.environ[CAPPED_ENV] = '1'
    os.environ[WORKERS_ENV] = str(count)
    sys.stderr.write(f'RAM cap: {cap_gb} GB shared by every child process ({count} test workers).\n')
    code = command(rest)
    if job is not None and reached(job, cap_gb):
        sys.stderr.write(
            f'RAM cap of {cap_gb} GB reached: some process was denied memory, so the run fails. '
            'Run fewer stages at once, or ask the user before raising the cap.\n'
        )
        return code or 1
    return code
