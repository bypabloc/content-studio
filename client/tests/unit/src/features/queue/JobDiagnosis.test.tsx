import { cleanup, fireEvent, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';

import { JobDiagnosis } from '@/features/queue/JobDiagnosis';
import { t } from '@/shared/i18n/t';

import { api, renderWith, STATUS } from '../../../assistant-harness';

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe('JobDiagnosis (spec 055, AC-5)', () => {
  it('Given un trabajo con error When se diagnostica Then el diálogo muestra la causa y los pasos', async () => {
    const fetchMock = api({
      '/llm/status': STATUS,
      'POST /jobs': { id: 8 },
      '/jobs': [{ id: 8, kind: 'llm.job_diagnose', status: 'done' }],
      '/llm/jobs/8/result': { cause: 'Faltó VRAM.', steps: ['Cierra otras apps.'], retry: true, job_id: 4 },
    });
    renderWith(<JobDiagnosis jobId={4} />, fetchMock);

    fireEvent.click(await screen.findByRole('button', { name: t('queue.diagnose') }));
    fireEvent.click(await screen.findByRole('button', { name: t('llm.button.diagnose') }));

    expect(await screen.findByText('Faltó VRAM.')).toBeTruthy();
    expect(screen.getByText('1. Cierra otras apps.')).toBeTruthy();
    expect(screen.getByText(t('queue.diagnose.retry_yes'))).toBeTruthy();
  });

  it('«Seguir en el chat» crea una conversación con el trabajo y abre la sección Asistente', async () => {
    const fetchMock = api({ '/llm/status': STATUS, 'POST /llm/chats': { id: 12 } });
    renderWith(<JobDiagnosis jobId={4} />, fetchMock);

    fireEvent.click(await screen.findByRole('button', { name: t('queue.diagnose') }));
    fireEvent.click(await screen.findByRole('button', { name: t('queue.diagnose.chat') }));

    await waitFor(() => expect(window.location.hash).toBe('#/assistant?chat=12'));
    window.location.hash = '';
  });

  it('con el asistente apagado no aparece', async () => {
    const fetchMock = api({ '/llm/status': { ...STATUS, enabled: false } });
    renderWith(<JobDiagnosis jobId={4} />, fetchMock);

    await new Promise((done) => setTimeout(done, 0));
    expect(screen.queryByRole('button', { name: t('queue.diagnose') })).toBeNull();
  });
});
