import { expect, test } from '@playwright/test';
import { openApp } from '../support/app';
import { llmReplies } from '../support/llm';

test('AC-2, AC-3: elegir Claude para Subtítulos queda guardado; las tarjetas muestran plan y el aviso de Codex', async ({ page }) => {
  const { calls } = await openApp(page, { replies: llmReplies() });
  await page.goto('/#/settings');

  await page.getByRole('combobox', { name: 'Subtítulos' }).click();
  await page.getByRole('option', { name: 'Claude' }).click();

  await expect.poll(() => calls.find((call) => call.method === 'PUT' && call.path === '/settings/llm.provider.subtitles')?.body).toEqual({ value: 'claude' });
  await expect(page.getByText('Plan: max')).toBeVisible();
  await expect(page.getByText('OpenAI permite este acceso solo para uso personal: no lo uses en un servicio comercial.')).toBeVisible();
  await expect(page.getByRole('combobox', { name: 'Subtítulos' })).toHaveValue('Claude');
});
