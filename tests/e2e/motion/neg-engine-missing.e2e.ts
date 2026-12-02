import { expect, test } from '@playwright/test';
import { openApp } from '../support/app';
import { goToMotion, motionReplies } from '../support/motion';

// Spec 051, AC-7: sin Remotion, la sección avisa y el botón lleva a Motores con el motor resaltado.
test('AC-7: sin el motor, el aviso lleva a Motores', async ({ page }) => {
  await openApp(page, { replies: motionReplies({ engineReady: false }) });
  await goToMotion(page);

  await expect(page.getByText('Para hacer videos de motion falta el motor Remotion.')).toBeVisible();
  await expect(page.getByRole('button', { name: 'Vista previa' })).toHaveCount(0);
  await page.getByRole('button', { name: 'Instalar Remotion' }).click();

  await expect(page).toHaveURL(/#\/engines\?engine=remotion$/);
  await expect(page.getByRole('main').getByRole('heading', { name: 'Motores', level: 2 })).toBeVisible();
});
