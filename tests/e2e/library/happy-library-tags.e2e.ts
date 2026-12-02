import { expect, test } from '@playwright/test';
import { openApp } from '../support/app';
import { goToLibrary, libraryReplies, libraryState } from '../support/library';
import { combine, llmReplies } from '../support/llm';

test('spec 056 AC-6: «Sugerir etiquetas» propone etiquetas y cada una se agrega con un clic', async ({ page }) => {
  const { calls } = await openApp(page, { replies: combine(llmReplies(), libraryReplies(libraryState())) });
  await goToLibrary(page);

  await page.getByRole('button', { name: 'Abrir charla.mp4' }).click();
  const dialog = page.getByRole('dialog', { name: 'charla.mp4' });
  await dialog.getByRole('button', { name: 'Sugerir etiquetas' }).click();
  await expect(dialog.getByText('Título sugerido: Charla sobre café')).toBeVisible();
  await dialog.getByRole('button', { name: 'Agregar café' }).click();

  await expect(dialog.getByRole('button', { name: 'Agregar café' })).toHaveCount(0);
  await expect(dialog.getByRole('button', { name: 'Agregar entrevista' })).toBeVisible();
  const tagged = calls.find((call) => call.method === 'POST' && /^\/library\/\d+\/tags$/.test(call.path));
  expect(tagged?.body).toEqual({ name: 'café' });
});
