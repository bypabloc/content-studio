import { expect, setTheme, test } from './fixture';

// Motion (spec 051, AC-8) en la app real, en claro y en oscuro, con su captura del formulario. Con --data=real muestra
// las salidas del usuario en los selectores del historial; no encola nada.
for (const theme of ['light', 'dark'] as const) {
  test(`motion: the section in ${theme}`, async ({ app, shot, settled }) => {
    await setTheme(app, theme);
    await app.getByRole('navigation').getByRole('link', { name: 'Motion' }).click();
    await expect(app.getByRole('main').getByRole('heading', { name: 'Motion', level: 2, exact: true })).toBeVisible();
    // Sin el motor instalado, la sección muestra el aviso; con él, el formulario de la primera composición.
    await expect(app.getByRole('button', { name: /^(Vista previa|Instalar Remotion)$/ })).toBeVisible();
    // Los selectores cargan su picker aparte: la captura espera a que se vean en vez de su esqueleto.
    if (await app.getByRole('button', { name: 'Vista previa' }).isVisible()) {
      await expect(app.getByRole('combobox', { name: 'Formato', exact: true })).toBeVisible();
    }
    await settled();
    await setTheme(app, theme);
    await shot(`motion-check-${theme}`);
  });
}
