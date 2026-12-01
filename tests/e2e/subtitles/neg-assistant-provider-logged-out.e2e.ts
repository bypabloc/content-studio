import { expect, test } from '@playwright/test';
import { apiFixture, openApp } from '../support/app';
import { combine, llmReplies } from '../support/llm';
import { goToSubtitles, PROJECT, subtitleReplies } from '../support/subtitles';

test('AC-4: con Claude sin sesión para Subtítulos, no hay botón de IA y el enlace lleva a Ajustes', async ({ page }) => {
  const providers = apiFixture<{ id: string; logged_in: boolean | null }[]>('llm/providers').map((provider) =>
    provider.id === 'claude' ? { ...provider, logged_in: false, plan: null } : provider,
  );
  await openApp(page, { settings: { 'llm.provider.subtitles': 'claude' }, replies: combine(llmReplies({ providers }), subtitleReplies({ projects: [PROJECT] })) });
  await goToSubtitles(page);
  await page.getByRole('button', { name: 'Abrir', exact: true }).click();

  await expect(page.getByRole('button', { name: 'Corregir transcripción' })).toHaveCount(0);
  const link = page.getByRole('link', { name: 'Inicia sesión en Claude' }).first();
  await expect(link).toBeVisible();
  await link.click();
  await expect(page).toHaveURL(/#\/settings/);
});
