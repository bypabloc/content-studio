import type { Page } from '@playwright/test';
import { expect, setTheme, test } from './fixture';

// Spec 059: el lote 055–058 sobre la app y el server reales, con Claude (la suscripción de este equipo) para el guion y
// para el grupo general: escribir con IA, auditar, el chat y la cuota en Ajustes.

/** Espera a que se vayan los avisos («Trabajo terminado»), que taparían la captura; si alguno queda, sigue igual. */
async function noToasts(app: Page): Promise<void> {
  await expect(app.locator('[data-sonner-toast]')).toHaveCount(0, { timeout: 15_000 }).catch(() => undefined);
}

test('059 AC-2: escribir con IA, auditar y chat con Claude; cuota en Ajustes', async ({ app, shot, settled }) => {
  test.setTimeout(600_000);
  await app.locator('a[href="#/settings"]').first().click();
  await settled();
  for (const group of ['Revisar el guion', 'Diagnóstico, etiquetas y chat']) {
    const select = app.getByRole('combobox', { name: group });
    await expect(select).toBeVisible({ timeout: 30_000 });
    await select.click();
    await app.getByRole('option', { name: 'Claude' }).click();
    await expect(select).toHaveValue('Claude');
  }

  await app.locator('a[href="#/narration"]').first().click();
  await settled();
  await app.getByRole('button', { name: 'Escribir con IA' }).click();
  const dialog = app.getByRole('dialog', { name: 'Escribir un guion con IA' });
  await dialog.getByRole('textbox', { name: 'Tema' }).fill('cómo ordenar el escritorio en diez minutos');
  await dialog.getByRole('spinbutton', { name: 'Duración en segundos' }).fill('30');
  await dialog.getByRole('button', { name: 'Escribir guion' }).click();
  const use = dialog.getByRole('button', { name: 'Usar este guion' });
  await expect(use).toBeVisible({ timeout: 180_000 });
  await noToasts(app);
  await use.scrollIntoViewIfNeeded();
  await shot('narration-draft-claude-light');
  await use.click();
  await expect(app.getByRole('textbox', { name: 'Guion' })).not.toHaveValue('');

  await app.getByRole('button', { name: 'Auditar con IA' }).click();
  const report = app.getByRole('region', { name: 'Auditoría del guion' });
  await expect(report).toBeVisible({ timeout: 180_000 });
  await noToasts(app);
  await report.getByText(/^Párrafo /).first().scrollIntoViewIfNeeded();
  await shot('narration-audit-claude-light');

  await app.locator('a[href="#/assistant"]').first().click();
  await settled();
  await app.getByRole('main').getByRole('button', { name: 'Nueva conversación' }).first().click();
  await app.getByRole('textbox', { name: 'Mensaje' }).fill('¿Qué estilo de música de fondo va con un tutorial tranquilo? Responde en una oración.');
  await app.getByRole('button', { name: 'Enviar' }).click();
  const log = app.getByRole('log', { name: 'Conversaciones' });
  await expect(log.getByText('Asistente', { exact: true })).toBeVisible({ timeout: 180_000 });
  await noToasts(app);
  for (const theme of ['light', 'dark'] as const) {
    await setTheme(app, theme);
    await shot(`assistant-chat-claude-${theme}`);
  }
  await setTheme(app, 'light');

  // La cuota al final: Claude la informa con cada respuesta y Codex al volver a comprobar.
  await app.locator('a[href="#/settings"]').first().click();
  await settled();
  await app.getByRole('button', { name: 'Volver a comprobar' }).first().click();
  await settled();
  const quota = app.getByRole('group', { name: 'Cuota de la suscripción' });
  await expect(quota.first()).toBeVisible({ timeout: 60_000 });
  await noToasts(app);
  await quota.first().scrollIntoViewIfNeeded();
  await shot('settings-assistant-quota-light');
  // El diagnóstico de un trabajo con error queda en el e2e (queue/happy-job-diagnose) y en `studio llm diagnose`: aquí
  // haría falta elegir un archivo con el diálogo nativo, que en esta corrida no se pudo simular.
});
