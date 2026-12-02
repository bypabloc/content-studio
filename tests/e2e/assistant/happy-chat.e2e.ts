import { expect, test } from '@playwright/test';
import { openApp } from '../support/app';
import { combine, llmReplies } from '../support/llm';
import { chatReplies } from '../support/chat';

test('spec 057 AC-6: en la sección Asistente se crea una conversación, se escribe y llega la respuesta', async ({ page }) => {
  const { calls } = await openApp(page, { replies: combine(chatReplies(), llmReplies()) });
  await page.getByRole('navigation').getByRole('link', { name: 'Asistente' }).click();

  await page.getByRole('main').getByRole('button', { name: 'Nueva conversación' }).first().click();
  await page.getByRole('textbox', { name: 'Mensaje' }).fill('¿Qué música va con un tutorial?');
  await page.getByRole('button', { name: 'Enviar' }).click();

  const log = page.getByRole('log', { name: 'Conversaciones' });
  await expect(log.getByText('¿Qué música va con un tutorial?')).toBeVisible();
  await expect(log.getByText('Para un tutorial tranquilo, prueba lofi-chill a volumen bajo.')).toBeVisible();
  await expect(page.getByRole('textbox', { name: 'Mensaje' })).toHaveValue('');
  expect(calls.find((call) => call.method === 'POST' && call.path === '/llm/chats/1/messages')?.body).toEqual({
    content: '¿Qué música va con un tutorial?',
  });
});
