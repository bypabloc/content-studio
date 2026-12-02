"""Ficha de estilo a medio llenar (spec 049, D-3): lo medido se escribe; lo que hay que mirar queda indicado."""

from __future__ import annotations

from collections import Counter

NOT_COPIED = (
    'Logos, marcas, nombres y textos de la referencia',
    'Personas, caras, voces y fotos',
    'La música y los sonidos grabados (se sintetizan los propios)',
    'El video mismo o cualquier cuadro de él',
)


def render(name: str, duration: float, fps: float, colors: list[dict], cuts: dict, audio: dict, sheets: dict) -> str:
    """El Markdown de `ficha.md` con las secciones de la guía (03-imitar-estilos §3.5)."""
    strips = sheets.get('strips', [])
    strip_hint = f'medir en {strips[0]}' if strips else 'medir en las hojas de contacto'
    lines = [
        f'# {name}: ficha de estilo',
        '',
        f'Familia: por asignar · {duration:.1f} s · {fps:g} fps · hojas: {", ".join(sheets.get("contact", []))}',
        '',
        '## Resumen',
        '',
        'Por completar: qué lo hace reconocible, en 3 o 4 frases (mira las hojas con image-reader).',
        '',
        '## Paleta',
        '',
        '| Rol | Hex | Participación | Cómo se midió |',
        '| :--- | :--- | :--- | :--- |',
        *(f'| por asignar | `{c["hex"]}` | {c["share"] * 100:.1f} % | k-means, 1 cuadro por segundo |' for c in colors),
        '',
        'Colores exactos: `uv run studio motion pick <video> --at <s> --xy <x>,<y>`.',
        '',
        '## Tipografía',
        '',
        '| Rol | Aspecto | Google Fonts | Peso | Tamaño a 1080 | Interletrado | Caja |',
        '| :--- | :--- | :--- | :--- | :--- | :--- | :--- |',
        f'| por medir | {strip_hint} | | | | | |',
        '',
        '## Layout (1080x1920)',
        '',
        f'Por medir en las hojas: márgenes y zonas del titular, del contenido y de la narración ({strip_hint}).',
        '',
        '## Items',
        '',
        '| Item | Descripción | Estados | Segundos | Componente del tema |',
        '| :--- | :--- | :--- | :--- | :--- |',
        '| por completar | | | | |',
        '',
        '## Animaciones',
        '',
        '| Efecto | Elemento | Cuadros | Curva | Retardo | Medido en |',
        '| :--- | :--- | :--- | :--- | :--- | :--- |',
        *(f'| por medir | | | | | strip-{n}.png |' for n in range(len(strips))),
        '',
        '## Transiciones',
        '',
        f'Por medir: cómo se pasa de una escena a otra ({strip_hint}).',
        '',
        '## Escenas',
        '',
        '| Tramo (s) | Cuadros | Qué pasa |',
        '| :--- | :--- | :--- |',
        *(f'| {s["start"]:.2f}–{s["end"]:.2f} | {s["frames"]} | por completar |' for s in cuts['scenes']),
        '',
        '## Diseño sonoro',
        '',
        *_sound(audio),
        '',
        '## Lo que no se copia',
        '',
        *(f'- {item}' for item in NOT_COPIED),
        '',
    ]
    return '\n'.join(lines)


def _sound(audio: dict) -> list[str]:
    events = audio['events']
    if not events and audio.get('bed_db') is None:
        return ['El video no tiene audio: no hay eventos de sonido que medir.']
    counts = Counter(event['class'] for event in events)
    return [
        f'{len(events)} eventos ({audio["per_minute"]} por minuto) sobre un fondo de {audio["bed_db"]} dB.',
        '',
        '| Clase | Veces | Tipo de animación |',
        '| :--- | :--- | :--- |',
        *(f'| {kind} | {count} | por asignar |' for kind, count in counts.most_common()),
    ]
