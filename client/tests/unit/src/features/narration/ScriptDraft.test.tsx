import { cleanup, fireEvent, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';

import { ScriptDraft } from '@/features/narration/ScriptDraft';
import { t } from '@/shared/i18n/t';

import { api, renderWith, STATUS } from '../../../assistant-harness';

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

const draft = { title: 'Café', text: 'Hoy hablamos de café.', estimated_seconds: 2.1, issues: 0 };
const routes = {
  '/llm/status': STATUS,
  'POST /jobs': { id: 9 },
  '/jobs': [{ id: 9, kind: 'llm.script_draft', status: 'done' }],
  '/llm/jobs/9/result': draft,
};

async function write(onChange: (text: string) => void, text = '') {
  renderWith(<ScriptDraft text={text} style="friendly" onChange={onChange} />, api(routes));
  fireEvent.click(await screen.findByRole('button', { name: t('llm.button.draft') }));
  fireEvent.change(screen.getByRole('textbox', { name: t('llm.draft.topic') }), { target: { value: 'café' } });
  fireEvent.change(screen.getByRole('textbox', { name: t('llm.draft.notes') }), { target: { value: 'corto' } });
  fireEvent.click(screen.getByRole('button', { name: t('llm.draft.generate') }));
  fireEvent.click(await screen.findByRole('button', { name: t('llm.draft.use') }));
}

describe('ScriptDraft (spec 056, AC-4)', () => {
  it('WHEN se escribe con un tema y se usa THEN el editor recibe el guion', async () => {
    const onChange = vi.fn();
    await write(onChange);
    expect(onChange).toHaveBeenCalledWith('Hoy hablamos de café.');
  });

  it('con texto en el editor pide confirmar; si se cancela, no cambia nada', async () => {
    const onChange = vi.fn();
    const confirm = vi.spyOn(window, 'confirm').mockReturnValue(false);
    await write(onChange, 'Lo que ya había.');
    expect(confirm).toHaveBeenCalled();
    expect(onChange).not.toHaveBeenCalled();
  });

  it('con el asistente apagado no aparece', async () => {
    renderWith(<ScriptDraft text="" onChange={vi.fn()} />, api({ '/llm/status': { ...STATUS, enabled: false } }));
    await new Promise((done) => setTimeout(done, 0));
    expect(screen.queryByRole('button', { name: t('llm.button.draft') })).toBeNull();
  });
});
