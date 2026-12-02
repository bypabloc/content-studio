import { expect, test } from '@playwright/test';
import { openApp } from '../support/app';
import { combine, llmReplies } from '../support/llm';
import { goToMotion, motionReplies } from '../support/motion';

test('spec 056 AC-5: «Llenar con IA» pone los textos propuestos en el formulario de la composición', async ({ page }) => {
  const { calls } = await openApp(page, { replies: combine(llmReplies(), motionReplies({ engineReady: true })) });
  await goToMotion(page);

  await page.getByRole('textbox', { name: 'De qué trata el video' }).fill('Un video sobre el café de la mañana');
  await page.getByRole('button', { name: 'Llenar con IA' }).click();

  await expect(page.getByRole('textbox', { name: /title/ })).toHaveValue('Café de _mañana_');
  await expect(page.getByRole('textbox', { name: /signature/ })).toHaveValue('mi canal');
  expect(calls.find((call) => call.method === 'POST' && call.path === '/jobs')?.body).toEqual({
    kind: 'llm.motion_props',
    params: { composition: 'violet-night-catalog', text: 'Un video sobre el café de la mañana' },
  });
});
