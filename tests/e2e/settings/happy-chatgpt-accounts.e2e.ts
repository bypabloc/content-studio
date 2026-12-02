import { expect, test } from '@playwright/test';
import { apiFixture, openApp } from '../support/app';
import { combine, llmReplies } from '../support/llm';

const chatgpt = { id: 'chatgpt', installed: true, logged_in: true, plan: null, models: [], personal_use_only: false, experimental: true, plan_usage: true };

test('spec 058 AC-5: la tarjeta de ChatGPT lista las dos cuentas y activa la guardada', async ({ page }) => {
  let accounts = [
    { subject: 'a', email: 'persona@example.com', plan: null, state: 'signed_in', active: true },
    { subject: 'b', email: 'trabajo@example.com', plan: null, state: 'signed_in', active: false },
  ];
  const own = combine(({ method, path }) => {
    if (method === 'GET' && path === '/llm/chatgpt/status') return apiFixture('llm/chatgpt-status-signed-in');
    if (method === 'GET' && path.startsWith('/llm/providers')) return [...apiFixture<unknown[]>('llm/providers'), chatgpt];
    if (method === 'GET' && path === '/llm/chatgpt/accounts') return accounts;
    if (method === 'POST' && path === '/llm/chatgpt/accounts/b/activate') {
      accounts = accounts.map((account) => ({ ...account, active: account.subject === 'b' }));
      return accounts;
    }
    return undefined;
  }, llmReplies());
  const { calls } = await openApp(page, { replies: own });
  await page.goto('/#/settings');

  const group = page.getByRole('group', { name: 'Cuentas' });
  await expect(group.getByText('persona@example.com')).toBeVisible();
  await group.getByRole('button', { name: 'Usar trabajo@example.com' }).click();

  await expect(group.getByRole('button', { name: 'Usar persona@example.com' })).toBeVisible();
  expect(calls.some((call) => call.method === 'POST' && call.path === '/llm/chatgpt/accounts/b/activate')).toBe(true);
});
