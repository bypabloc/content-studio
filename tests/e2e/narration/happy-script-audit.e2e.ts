import { expect, test } from '@playwright/test';
import { openApp } from '../support/app';
import { combine, llmReplies } from '../support/llm';
import { goToNarration, narrationReplies, type NarrationState } from '../support/narration';

test('spec 055 AC-4: «Auditar con IA» muestra la nota, la duración y los hallazgos con su párrafo', async ({ page }) => {
  const state: NarrationState = { jobs: [] };
  const { calls } = await openApp(page, { replies: combine(llmReplies(), narrationReplies(state)) });
  await goToNarration(page);

  const script = page.getByRole('textbox', { name: 'Guion' });
  await script.fill('Hoy te muestro cómo ordenar tu escritorio.\n\nSaca lo que no usas y limpia.');
  await page.getByRole('button', { name: 'Auditar con IA' }).click();

  const report = page.getByRole('region', { name: 'Auditoría del guion' });
  await expect(report.getByText('Nota: 7/10')).toBeVisible();
  await expect(report.getByText('Duración estimada: 6.2 s')).toBeVisible();
  await expect(report.getByText('Párrafo 2')).toBeVisible();
  await expect(report.getByText('El segundo párrafo junta dos ideas: sepáralas.')).toBeVisible();
  await expect(script).toHaveValue('Hoy te muestro cómo ordenar tu escritorio.\n\nSaca lo que no usas y limpia.');
  const posted = calls.find((call) => call.method === 'POST' && call.path === '/jobs')?.body as { kind: string };
  expect(posted.kind).toBe('llm.script_audit');
});
