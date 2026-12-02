import { cleanup, fireEvent, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';

import { kindLabel, ScriptAudit } from '@/features/narration/ScriptAudit';
import { t } from '@/shared/i18n/t';

import { api, calls, renderWith, STATUS } from '../../../assistant-harness';

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const audit = {
  summary: 'Claro y corto.',
  score: 8,
  hook: 'Directo.',
  findings: [
    { index: 0, kind: 'hook', severity: 'warn', text: 'Promete algo concreto.' },
    { index: 1, kind: 'tone', severity: 'info', text: 'Tono cercano.' },
  ],
  estimated_seconds: 12.5,
  paragraphs: 2,
};

describe('ScriptAudit (spec 055, AC-4)', () => {
  it('WHEN se audita THEN muestra nota, duración, resumen y hallazgos con su párrafo', async () => {
    const fetchMock = api({
      '/llm/status': STATUS,
      'POST /jobs': (body: unknown) => ({ id: 5, ...(body as object) }),
      '/jobs': [{ id: 5, kind: 'llm.script_audit', status: 'done' }],
      '/llm/jobs/5/result': audit,
    });
    renderWith(<ScriptAudit text={'Hola.\n\nChao.'} style="friendly" />, fetchMock);

    fireEvent.click(await screen.findByRole('button', { name: t('llm.button.audit') }));

    expect(await screen.findByText(t('llm.audit.score', { score: 8 }))).toBeTruthy();
    expect(screen.getByText(t('llm.audit.duration', { seconds: 12.5 }))).toBeTruthy();
    expect(screen.getByText(t('llm.audit.paragraph', { number: 2 }))).toBeTruthy();
    expect(screen.getByText('Promete algo concreto.')).toBeTruthy();
    expect(screen.getByText(t('llm.audit.kind.tone'))).toBeTruthy();
    expect(calls(fetchMock)).toContain('POST /jobs');
    const posted = fetchMock.mock.calls.find(([, init]) => (init as RequestInit | undefined)?.method === 'POST');
    const init = posted ? (posted[1] as RequestInit) : undefined;
    expect(JSON.parse(String(init?.body))).toEqual({ kind: 'llm.script_audit', params: { text: 'Hola.\n\nChao.', style: 'friendly' } });
  });

  it('un informe sin hallazgos lo dice; un tipo desconocido se muestra tal cual', async () => {
    const fetchMock = api({
      '/llm/status': STATUS,
      'POST /jobs': { id: 6 },
      '/jobs': [{ id: 6, kind: 'llm.script_audit', status: 'done' }],
      '/llm/jobs/6/result': { ...audit, findings: [] },
    });
    renderWith(<ScriptAudit text="Hola." />, fetchMock);

    fireEvent.click(await screen.findByRole('button', { name: t('llm.button.audit') }));

    expect(await screen.findByText(t('llm.audit.empty'))).toBeTruthy();
    expect(kindLabel('otro')).toBe('otro');
  });
});
