import { expect, test } from '@playwright/test';
import { openApp } from '../support/app';
import { combine, llmReplies } from '../support/llm';
import { chatReplies } from '../support/chat';

test('spec 057 AC-7: «Ejecutar» encola la acción propuesta y la muestra en la cola con su trabajo', async ({ page }) => {
  const { calls } = await openApp(page, { replies: combine(chatReplies({ actions: true }), llmReplies()) });
  await page.getByRole('navigation').getByRole('link', { name: 'Asistente' }).click();

  const action = page.getByRole('group', { name: 'Crear música' });
  await expect(action.getByText('"lofi-chill"')).toBeVisible();
  await action.getByRole('button', { name: 'Ejecutar' }).click();

  await expect(action.getByText('En la cola: trabajo 55')).toBeVisible();
  expect(calls.find((call) => call.method === 'POST' && call.path === '/llm/chats/1/actions')?.body).toEqual({ message: 1, action: 0 });
});
