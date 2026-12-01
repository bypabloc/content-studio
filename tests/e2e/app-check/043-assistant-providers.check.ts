import { expect, setTheme, test } from './fixture';

// Spec 043: Ajustes > Asistente con el estado real de los CLIs, en claro y en oscuro, y una revisión del guion con
// Claude (la suscripción de este equipo) sobre el server real.
test('043 AC-2/AC-4/AC-5: proveedor por tarea en Ajustes y «Revisar con IA» con Claude', async ({ app, shot, settled }) => {
  await app.locator('a[href="#/settings"]').first().click();
  await settled();
  const script = app.getByRole('combobox', { name: 'Revisar el guion' });
  await expect(script).toBeVisible({ timeout: 30_000 });
  for (const theme of ['light', 'dark'] as const) {
    await setTheme(app, theme);
    await app.getByText('Proveedor por tarea').scrollIntoViewIfNeeded();
    await shot(`settings-assistant-providers-${theme}`);
  }
  await setTheme(app, 'light');
  await script.click();
  await app.getByRole('option', { name: 'Claude' }).click();
  await expect(script).toHaveValue('Claude');

  await app.locator('a[href="#/narration"]').first().click();
  await settled();
  await app.getByRole('textbox', { name: 'Guion' }).fill('Tienes 24 horas; es DEMO.\n\nSon 3 pasos; nada más.');
  await app.getByRole('button', { name: 'Revisar con IA' }).click();
  await expect(app.getByRole('region', { name: 'Sugerencias para el guion' })).toBeVisible({ timeout: 120_000 });
  await shot('narration-review-claude-light');
});
