import { expect, test } from '@playwright/test';
import { openApp, setDialogPick } from '../support/app';
import { newVoicesState, openAna, voicesReplies } from '../support/voices';

test('AC-6 (spec 047): sugerir tramos transcribe el archivo y elegir uno fija el inicio y el fin', async ({ page }) => {
  const state = newVoicesState();
  const { calls } = await openApp(page, { replies: voicesReplies(state) });
  await setDialogPick(page, ['C:/media/podcast.mp3']);
  await openAna(page);

  await page.getByRole('button', { name: 'Importar', exact: true }).click();
  await page.getByRole('button', { name: 'Elegir archivo' }).click();
  await expect(page.getByText('podcast.mp3')).toBeVisible();
  await page.getByRole('button', { name: 'Sugerir tramos' }).click();

  await expect(page.getByText('Hoy vamos a hablar de cómo se arma una buena historia.')).toBeVisible();
  await page.getByRole('button', { name: 'Usar 3.2–13.4 s' }).click();

  await expect(page.getByRole('spinbutton', { name: /Inicio/ })).toHaveValue('3.2');
  await expect(page.getByRole('spinbutton', { name: /Fin/ })).toHaveValue('13.4');
  const transcribe = calls.find((call) => call.method === 'POST' && call.path === '/jobs');
  expect(transcribe?.body).toEqual({
    kind: 'transcribe',
    params: { input: 'C:/media/podcast.mp3', model: 'large-v3-turbo', language: 'auto' },
  });
});
