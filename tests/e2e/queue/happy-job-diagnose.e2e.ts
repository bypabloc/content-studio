import { expect, test } from '@playwright/test';
import { apiFixture, openApp, type Replies } from '../support/app';
import { combine, llmReplies } from '../support/llm';

/** La cola de siempre más el trabajo del diagnóstico: el trabajo con error no desaparece mientras se diagnostica. */
function diagnoseReplies(): Replies {
  const job = { id: 950, kind: 'llm.job_diagnose', status: 'done', params: {}, output_dir: 'C:/fake/out/llm', resource: 'cpu' };
  let posted = false;
  return ({ method, path, body }) => {
    if (method === 'POST' && path === '/jobs' && (body as { kind?: string }).kind === 'llm.job_diagnose') {
      posted = true;
      return job;
    }
    if (method === 'GET' && path === '/jobs' && posted) return [...(apiFixture('jobs') as unknown[]), job];
    if (method === 'GET' && path === '/llm/jobs/950/result') return apiFixture('llm/job_diagnose');
    return undefined;
  };
}

test('spec 055 AC-5: «Diagnosticar» en un trabajo con error explica la causa y los pasos', async ({ page }) => {
  const { calls } = await openApp(page, { replies: combine(diagnoseReplies(), llmReplies()) });

  await page.locator('[data-job="4"]').getByRole('button', { name: 'Diagnosticar' }).click();
  const dialog = page.getByRole('dialog', { name: 'Por qué falló el trabajo 4' });
  await dialog.getByRole('button', { name: 'Diagnosticar con IA' }).click();

  await expect(dialog.getByText('El motor de música se quedó sin memoria de video.')).toBeVisible();
  await expect(dialog.getByText('1. Cierra otras apps que usen la GPU.')).toBeVisible();
  await expect(dialog.getByText('Cambia algo antes de reintentar.')).toBeVisible();
  expect(calls.find((call) => call.method === 'POST' && call.path === '/jobs')?.body).toEqual({
    kind: 'llm.job_diagnose',
    params: { job_id: 4 },
  });
});
