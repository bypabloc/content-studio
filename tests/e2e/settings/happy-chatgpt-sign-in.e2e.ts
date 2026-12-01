import { expect, test } from '@playwright/test';
import { apiFixture, openApp } from '../support/app';
import { combine, llmReplies } from '../support/llm';

const chatgpt = { id: 'chatgpt', installed: true, plan: null, models: [], personal_use_only: false, experimental: true };

test('AC-6, AC-7: Continue with ChatGPT abre el navegador, espera el login y ChatGPT queda en Proveedor por tarea', async ({ page }) => {
  let started = false;
  let polls = 0;
  const providers = () => [
    ...apiFixture<unknown[]>('llm/providers'),
    polls > 1 ? { ...chatgpt, logged_in: true, plan: 'plus', plan_usage: true } : { ...chatgpt, logged_in: false, plan_usage: false },
  ];
  const own = combine(({ method, path }) => {
    if (method === 'POST' && path === '/llm/chatgpt/login') {
      started = true;
      return { auth_url: 'https://auth.openai.com/oauth/authorize?client_id=dynamic_agent_client' };
    }
    if (method === 'GET' && path === '/llm/chatgpt/status') {
      if (!started) return apiFixture('llm/chatgpt-status-signed-out');
      polls += 1;
      return polls > 1 ? apiFixture('llm/chatgpt-status-signed-in') : { ...apiFixture('llm/chatgpt-status-signed-out'), state: 'pending' };
    }
    if (method === 'GET' && path.startsWith('/llm/providers')) return providers();
    return undefined;
  }, llmReplies());
  await openApp(page, { replies: own });
  await page.goto('/#/settings');

  await expect(page.getByText('Experimental')).toBeVisible();
  await page.getByRole('button', { name: 'Continue with ChatGPT' }).click();

  await expect(page.getByText('Termina el inicio de sesión en tu navegador…')).toBeVisible();
  await expect.poll(() => page.evaluate(() => (window as unknown as { __commands: string[] }).__commands)).toContain('plugin:opener|open_url');
  await expect(page.getByText('Sesión iniciada como persona@example.com · plan plus')).toBeVisible({ timeout: 10_000 });
  await page.getByRole('combobox', { name: 'Revisar el guion' }).click();
  await expect(page.getByRole('option', { name: 'ChatGPT (con tu cuenta)' })).toBeVisible();
});
