"""La página que ve el navegador al volver de Sign in with ChatGPT (spec 045, D-1 y D-2).

HTML autocontenido, sin red ni fuentes externas: los colores, el radio y las tipografías son los de
`client/src/styles/tokens.css` (spec 040), en claro y en oscuro según el sistema.
"""

from __future__ import annotations

from html import escape

from content_studio.messages import t

STYLE = """
:root{color-scheme:light dark;--bg:oklch(0.975 0.005 80);--fg:oklch(0.205 0.012 60);--fg2:oklch(0.42 0.012 60);
--card:oklch(0.993 0.003 80);--border:oklch(0.885 0.008 70);--muted:oklch(0.5 0.012 60);--ok:oklch(0.55 0.135 62);
--ok-soft:oklch(0.94 0.04 78);--bad:oklch(0.55 0.19 27);--bad-soft:oklch(0.95 0.03 25);--radius:0.3rem;
--sans:'Instrument Sans','Segoe UI Variable Text',ui-sans-serif,system-ui,sans-serif;
--mono:'JetBrains Mono',ui-monospace,'Cascadia Mono',monospace}
@media (prefers-color-scheme: dark){:root{--bg:oklch(0.165 0.006 65);--fg:oklch(0.95 0.008 80);
--fg2:oklch(0.8 0.01 75);--card:oklch(0.2 0.007 65);--border:oklch(0.3 0.008 65);--muted:oklch(0.7 0.012 70);
--ok:oklch(0.8 0.145 75);--ok-soft:oklch(0.29 0.035 65);--bad:oklch(0.8 0.13 27);--bad-soft:oklch(0.32 0.06 25)}}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;display:grid;place-items:center;padding:24px;background:var(--bg);color:var(--fg);
font:400 15px/1.55 var(--sans);-webkit-font-smoothing:antialiased}
main{width:100%;max-width:440px;background:var(--card);border:1px solid var(--border);
border-radius:calc(var(--radius)*1.4);padding:32px;box-shadow:0 1px 2px oklch(0 0 0/.06),0 8px 24px oklch(0 0 0/.06)}
.overline{margin:0 0 24px;font:600 11px/1 var(--mono);letter-spacing:.14em;text-transform:uppercase;color:var(--muted)}
.mark{width:52px;height:52px;border-radius:999px;display:grid;place-items:center;margin-bottom:16px;
background:var(--soft);color:var(--tone)}
.ok{--tone:var(--ok);--soft:var(--ok-soft)}.bad{--tone:var(--bad);--soft:var(--bad-soft)}
h1{margin:0 0 8px;font-size:22px;line-height:1.25;font-weight:600;letter-spacing:-.01em}
p{margin:0;color:var(--fg2)}.close{margin-top:24px;padding-top:16px;border-top:1px solid var(--border);
font-size:13px;color:var(--muted)}code{font:500 12px var(--mono);background:var(--bg);border:1px solid var(--border);
border-radius:var(--radius);padding:2px 6px}
"""
ICONS = {
    'ok': '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    'bad': '<path d="M12 6.5v7.5" stroke-width="3.2"/>'
    '<circle cx="12" cy="18" r="1.6" fill="currentColor" stroke="none"/>',
}


SVG = (
    '<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
)


def render(locale: str, error: str | None = None) -> str:
    """La página de éxito o, con `error`, la de error con su código escapado."""
    if error:
        kind, title, body = (
            'bad',
            t('llm.chatgpt.callback.failed_title', locale),
            t('llm.chatgpt.callback.failed_body', locale),
        )
        template = escape(t('llm.chatgpt.callback.code', locale, code='\0'))
        footer = template.replace('\0', f'<code>{escape(error)}</code>')
    else:
        kind, title, body = 'ok', t('llm.chatgpt.callback.ok_title', locale), t('llm.chatgpt.callback.ok_body', locale)
        footer = escape(t('llm.chatgpt.callback.close', locale))
    return (
        f'<!doctype html>\n<html lang="{escape(locale)}"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{escape(title)} · Content Studio</title><style>{STYLE}</style></head>'  # i18n-ignore: nombre de la app
        f'<body><main><p class="overline">Content Studio</p>'  # i18n-ignore: nombre de la app
        f'<div class="mark {kind}">{SVG}{ICONS[kind]}</svg></div><h1>{escape(title)}</h1>'
        f'<p>{escape(body)}</p><p class="close">{footer}</p></main></body></html>'
    )
