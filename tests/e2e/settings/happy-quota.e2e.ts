import { expect, test } from '@playwright/test';
import { apiFixture, openApp } from '../support/app';
import { llmReplies } from '../support/llm';

test('spec 058 AC-3: cada tarjeta de proveedor muestra su cuota: porcentaje usado o agotada', async ({ page }) => {
  const providers = (apiFixture('llm/providers') as Record<string, unknown>[]).map((provider) => {
    if (provider.id === 'codex') {
      return {
        ...provider,
        quota: {
          windows: [
            { window: 'five_hour', used_percent: 42, resets_at: null, status: null },
            { window: 'seven_day', used_percent: 7, resets_at: null, status: null },
          ],
          updated_at: '2026-12-02T16:00:00+00:00',
        },
      };
    }
    if (provider.id === 'claude') {
      return { ...provider, quota: { windows: [{ window: 'five_hour', used_percent: null, resets_at: null, status: 'rejected' }], updated_at: '2026-12-02T16:00:00+00:00' } };
    }
    return provider;
  });
  await openApp(page, { replies: llmReplies({ providers }) });
  await page.goto('/#/settings');

  const quotas = page.getByRole('group', { name: 'Cuota de la suscripción' });
  await expect(quotas.getByText('Ventana de 5 horas: 42 % usado')).toBeVisible();
  await expect(quotas.getByText('Semana: 7 % usado')).toBeVisible();
  await expect(quotas.getByText('Ventana de 5 horas: agotada')).toBeVisible();
});
