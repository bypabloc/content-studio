import { expect, setTheme, test } from './fixture';

// Spec 044, AC-7: la tarjeta de ChatGPT con tu cuenta en Ajustes > Asistente, sin sesión, en claro y en oscuro, sobre el
// server real. El login no se completa aquí: lo hace el usuario en su navegador.
test('044 AC-7: tarjeta de ChatGPT con Continue with ChatGPT y Experimental', async ({ app, shot, settled }) => {
  await app.locator('a[href="#/settings"]').first().click();
  await settled();
  const card = app.getByRole('button', { name: 'Continue with ChatGPT' });
  // La lista de proveedores pregunta a cada CLI (claude, codex y agy): puede tardar más de medio minuto.
  await expect(card).toBeVisible({ timeout: 120_000 });
  await expect(app.getByText('ChatGPT (con tu cuenta)')).toBeVisible();
  for (const theme of ['light', 'dark'] as const) {
    await setTheme(app, theme);
    await card.scrollIntoViewIfNeeded();
    await shot(`settings-chatgpt-card-${theme}`);
  }
});
