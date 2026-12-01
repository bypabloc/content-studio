"""Tope de RAM de las pruebas de devtools (spec 041): flag, workers y Job Object de Windows."""

from __future__ import annotations

import subprocess
import sys
import textwrap

import pytest

from devtools import mem_cap, paths


def test_ac1_default_cap_is_8_gb_and_flag_is_removed():
    """AC-1: sin flag, el tope es 8 GB; `--mem-cap` sale de los argumentos en cualquier posición."""
    assert mem_cap.parse(['--type=all']) == (8, ['--type=all'])
    assert mem_cap.parse(['--mem-cap=4', '--type=all']) == (4, ['--type=all'])
    assert mem_cap.parse(['run', '--mem-cap', '2']) == (2, ['run'])


@pytest.mark.parametrize('argv', [['--mem-cap=9'], ['--mem-cap=16']])
def test_ac2_raising_the_cap_needs_the_user(argv):
    """AC-2: el tope no sube de 8 GB: el error dice que lo autoriza el usuario."""
    with pytest.raises(ValueError, match='user'):
        mem_cap.parse(argv)


@pytest.mark.parametrize('argv', [['--mem-cap=0'], ['--mem-cap=x'], ['--mem-cap'], ['--mem-cap=2', '--mem-cap=3']])
def test_ac2_invalid_cap_values(argv):
    with pytest.raises(ValueError):
        mem_cap.parse(argv)


@pytest.mark.parametrize(
    ('cap', 'cores', 'expected'),
    [
        (8, 16, 6),  # (8192 - 2048) / 1024 = 6, igual al tope de 6 de vite.config.ts
        (8, 4, 2),  # la mitad de las CPU
        (4, 16, 2),  # (4096 - 2048) / 1024
        (2, 16, 1),  # sin margen: un worker igual
    ],
)
def test_ac3_workers_fit_in_the_cap(cap, cores, expected):
    """AC-3: los workers de vitest y Playwright caben en el tope (2 GB de reserva y 1 GB por worker), en la mitad de
    las CPU y en 6 como máximo."""
    assert mem_cap.workers(cap, cores) == expected


@pytest.mark.skipif(sys.platform != 'win32', reason='Job Objects are Windows-only')
def test_ac4_job_limits_the_children_and_reports_the_peak():
    """AC-4: un hijo de un proceso con tope de 1 GB no puede reservar 1,5 GB, y el pico del job llega al tope."""
    child = textwrap.dedent(
        """
        import subprocess, sys
        from devtools import mem_cap
        job = mem_cap.apply(1)
        grab = 'b = bytearray(1536 * 1024 * 1024)'
        code = subprocess.run([sys.executable, '-c', grab]).returncode
        print(code != 0, mem_cap.reached(job, 1))
        """
    )
    done = subprocess.run([sys.executable, '-c', child], cwd=paths.ROOT, capture_output=True, text=True, timeout=120)
    assert done.stdout.split() == ['True', 'True'], done.stdout + done.stderr


@pytest.mark.skipif(sys.platform != 'win32', reason='Job Objects are Windows-only')
def test_ac4_small_use_does_not_reach_the_cap():
    job = mem_cap.new_job(1)
    assert mem_cap.reached(job, 1) is False


def test_ac5_capped_run_warns_and_fails(monkeypatch, capsys):
    """AC-5: si el job llegó al tope, el comando avisa en stderr y sale con 1 aunque haya pasado."""
    monkeypatch.delenv(mem_cap.CAPPED_ENV, raising=False)
    monkeypatch.setattr(mem_cap, 'apply', lambda gb: 'job')
    monkeypatch.setattr(mem_cap, 'reached', lambda job, gb: True)
    assert mem_cap.run(lambda argv: 0, ['--type=unit']) == 1
    assert 'RAM cap of 8 GB' in capsys.readouterr().err


def test_ac5_capped_run_passes_args_and_sets_workers(monkeypatch):
    seen = {}
    monkeypatch.delenv(mem_cap.CAPPED_ENV, raising=False)
    monkeypatch.delenv(mem_cap.WORKERS_ENV, raising=False)
    monkeypatch.setattr(mem_cap, 'apply', lambda gb: seen.setdefault('gb', gb))
    monkeypatch.setattr(mem_cap, 'reached', lambda job, gb: False)
    monkeypatch.setattr(mem_cap.os, 'cpu_count', lambda: 16)

    def command(argv):
        seen['argv'] = argv
        seen['workers'] = mem_cap.os.environ[mem_cap.WORKERS_ENV]
        return 0

    assert mem_cap.run(command, ['--mem-cap=4', '--type=unit']) == 0
    assert seen == {'gb': 4, 'argv': ['--type=unit'], 'workers': '2'}


def test_ac5_nested_run_does_not_create_another_job(monkeypatch):
    monkeypatch.setenv(mem_cap.CAPPED_ENV, '1')
    monkeypatch.setattr(mem_cap, 'apply', lambda gb: pytest.fail('a nested devtools call must reuse the job'))
    assert mem_cap.run(lambda argv: 3, ['--type=unit']) == 3


def test_ac5_bad_flag_exits_2(monkeypatch, capsys):
    monkeypatch.delenv(mem_cap.CAPPED_ENV, raising=False)
    assert mem_cap.run(lambda argv: 0, ['--mem-cap=12']) == 2
    assert 'Ask the user' in capsys.readouterr().err


def test_ac5_job_that_cannot_be_created_exits_2(monkeypatch, capsys):
    monkeypatch.delenv(mem_cap.CAPPED_ENV, raising=False)

    def broken(gb):
        raise OSError('access denied')

    monkeypatch.setattr(mem_cap, 'apply', broken)
    assert mem_cap.run(lambda argv: 0, []) == 2
    assert 'Could not apply the RAM cap' in capsys.readouterr().err
