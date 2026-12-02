"""La página del callback de ChatGPT (spec 045, AC-1 y AC-2)."""

from __future__ import annotations

from content_studio.llm.chatgpt import page
from content_studio.messages import t


def test_ac1_success_page():
    html = page.render('es')

    assert html.startswith('<!doctype html>')
    assert '<html lang="es">' in html
    assert 'Content Studio' in html
    assert t('llm.chatgpt.callback.ok_title', 'es') in html
    assert t('llm.chatgpt.callback.ok_body', 'es') in html
    assert t('llm.chatgpt.callback.close', 'es') in html
    assert 'prefers-color-scheme: dark' in html
    assert '<link' not in html and '<script' not in html  # autocontenida: sin red


def test_ac1_success_page_in_english():
    html = page.render('en')

    assert '<html lang="en">' in html
    assert t('llm.chatgpt.callback.ok_title', 'en') in html


def test_ac2_error_page_escapes_the_code():
    html = page.render('es', '<script>x</script>')

    assert t('llm.chatgpt.callback.failed_title', 'es') in html
    assert t('llm.chatgpt.callback.ok_title', 'es') not in html
    assert '&lt;script&gt;x&lt;/script&gt;' in html
    assert '<script>' not in html
