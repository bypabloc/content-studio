import { expect, test } from '@playwright/test';
import { openApp } from '../support/app';
import { combine, llmReplies } from '../support/llm';
import { goToNarration, narrationReplies, type NarrationState } from '../support/narration';

test('spec 056 AC-4: «Escribir con IA» arma un guion desde un tema y «Usar este guion» lo pone en el editor', async ({ page }) => {
  const state: NarrationState = { jobs: [] };
  const { calls } = await openApp(page, { replies: combine(llmReplies(), narrationReplies(state)) });
  await goToNarration(page);

  await page.getByRole('button', { name: 'Escribir con IA' }).click();
  const dialog = page.getByRole('dialog', { name: 'Escribir un guion con IA' });
  await dialog.getByRole('textbox', { name: 'Tema' }).fill('ordenar el escritorio');
  await dialog.getByRole('button', { name: 'Escribir guion' }).click();
  await expect(dialog.getByText('Ordena tu escritorio · 9.1 s')).toBeVisible();
  await dialog.getByRole('button', { name: 'Usar este guion' }).click();

  await expect(page.getByRole('textbox', { name: 'Guion' })).toHaveValue("Tu escritorio dice mucho de ti.\n\nPrimero, saca todo lo que no usas cada día.\n\nAl final, deja solo lo esencial y empieza a trabajar.");
  const posted = calls.find((call) => call.method === 'POST' && call.path === '/jobs')?.body as { kind: string; params: { topic: string; duration: number } };
  expect(posted.kind).toBe('llm.script_draft');
  expect(posted.params).toMatchObject({ topic: 'ordenar el escritorio', duration: 60 });
});
