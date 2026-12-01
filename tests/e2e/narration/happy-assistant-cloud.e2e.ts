import { expect, test } from '@playwright/test';
import { openApp } from '../support/app';
import { combine, llmReplies } from '../support/llm';
import { goToNarration, narrationReplies, type NarrationState } from '../support/narration';

test('AC-4: con Claude para el guion y sin el modelo local, «Revisar con IA» corre y muestra el diff', async ({ page }) => {
  const state: NarrationState = { jobs: [] };
  await openApp(page, {
    settings: { 'llm.provider.script': 'claude' },
    replies: combine(llmReplies({ status: { runtime_installed: false } }), narrationReplies(state)),
  });
  await goToNarration(page);

  await page.getByRole('textbox', { name: 'Guion' }).fill('Tienes 24 horas; es DEMO.\n\nSon 3 pasos; nada más.');
  await page.getByRole('button', { name: 'Revisar con IA' }).click();

  await expect(page.getByRole('region', { name: 'Sugerencias para el guion' }).getByText('Regla 13: 24 → veinticuatro')).toBeVisible();
});
