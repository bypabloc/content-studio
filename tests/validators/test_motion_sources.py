"""Reglas del código de animación de server/motion/src/ (spec 048, AC-4, D-10): solo el cuadro mueve las cosas."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SOURCES = ROOT / 'server' / 'motion' / 'src'
TOKENS = 'tokens.ts'
FORBIDDEN = {
    'Math.random': re.compile(r'\bMath\.random\b'),
    '@keyframes': re.compile(r'@keyframes'),
    'animation:': re.compile(r'\banimation\s*:'),
    'transition:': re.compile(r'\btransition\s*:'),
    'setTimeout': re.compile(r'\bsetTimeout\b'),
    'setInterval': re.compile(r'\bsetInterval\b'),
}
HEX = re.compile(r'#[0-9a-fA-F]{3,8}\b')


def offenses(root: Path) -> list[str]:
    """`archivo:línea: patrón` por cada uso prohibido; los colores hex solo valen en tokens.ts."""
    found = []
    for path in sorted(root.rglob('*')):
        if path.suffix not in ('.ts', '.tsx') or not path.is_file():
            continue
        for number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
            names = [name for name, pattern in FORBIDDEN.items() if pattern.search(line)]
            if path.name != TOKENS and HEX.search(line):
                names.append('hex color outside tokens.ts')
            found += [f'{path.relative_to(root).as_posix()}:{number}: {name}' for name in names]
    return found


@pytest.mark.parametrize(
    'code',
    [
        'const x = Math.random();',
        '@keyframes spin { from {} }',
        "const s = {animation: 'spin 1s'};",
        "const s = {transition: 'opacity 1s'};",
        'setTimeout(() => {}, 10);',
        'setInterval(() => {}, 10);',
        "const c = '#ff00aa';",
    ],
)
def test_ac4_forbidden_patterns(tmp_path, code):
    """AC-4: cada patrón prohibido se informa con archivo y línea."""
    scene = tmp_path / 'scenes' / 'Scene.tsx'
    scene.parent.mkdir()
    scene.write_text('// escena\n' + code + '\n', encoding='utf-8')

    assert len(offenses(tmp_path)) == 1
    assert offenses(tmp_path)[0].startswith('scenes/Scene.tsx:2: ')


def test_ac4_hex_is_allowed_in_tokens(tmp_path):
    (tmp_path / TOKENS).write_text("export const bg = '#0E0E10';\n", encoding='utf-8')

    assert offenses(tmp_path) == []


def test_ac4_theme_is_clean():
    """AC-4: el proyecto versionado cumple las reglas."""
    assert SOURCES.is_dir()
    assert offenses(SOURCES) == []
