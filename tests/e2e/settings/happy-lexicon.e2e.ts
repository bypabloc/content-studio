import { expect, test } from '@playwright/test';
import { openApp } from '../support/app';

test('AC-5 (spec 054): agregar una palabra al léxico de pronunciación la guarda en narration.lexicon', async ({ page }) => {
  const { calls } = await openApp(page);
  await page.goto('/#/settings');

  await page.getByRole('textbox', { name: 'Palabra', exact: true }).fill('SQL');
  await page.getByRole('textbox', { name: 'Cómo se lee', exact: true }).fill('ese cu ele');
  await page.getByRole('button', { name: 'Agregar', exact: true }).click();

  await expect
    .poll(() => calls.find((call) => call.method === 'PUT' && call.path === '/settings/narration.lexicon')?.body)
    .toEqual({ value: { SQL: 'ese cu ele' } });
  await expect(page.getByText('SQL se lee «ese cu ele»')).toBeVisible();
});
