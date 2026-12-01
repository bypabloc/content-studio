import { expect, test } from '@playwright/test';
import { apiFixture, openApp } from '../support/app';
import { combine, llmReplies } from '../support/llm';

const chatgpt = { id: 'chatgpt', installed: true, logged_in: true, plan: 'plus', models: [], personal_use_only: false, experimental: true, plan_usage: false };

test('AC-7: con la sesión pero sin aprobar el uso del plan, avisa y no ofrece ChatGPT en Proveedor por tarea', async ({ page }) => {
  const own = combine(({ method, path }) => {
    if (method === 'GET' && path === '/llm/chatgpt/status') return apiFixture('llm/chatgpt-status-no-plan');
    if (method === 'GET' && path.startsWith('/llm/providers')) return [...apiFixture<unknown[]>('llm/providers'), chatgpt];
    return undefined;
  }, llmReplies());
  await openApp(page, { replies: own });
  await page.goto('/#/settings');

  await expect(page.getByText('Iniciaste sesión, pero no aprobaste usar tu plan. Vuelve a iniciar sesión y aprueba el uso del plan.')).toBeVisible();
  await expect(page.getByRole('button', { name: 'Continue with ChatGPT' })).toBeVisible();
  await page.getByRole('combobox', { name: 'Revisar el guion' }).click();
  await expect(page.getByRole('option', { name: 'Claude' })).toBeVisible();
  await expect(page.getByRole('option', { name: 'ChatGPT (con tu cuenta)' })).toHaveCount(0);
});
