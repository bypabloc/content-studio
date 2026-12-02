import { expect, test } from '@playwright/test';
import { openApp } from '../support/app';
import { goToMotion, motionReplies } from '../support/motion';
import { pickOption } from '../support/select';

// Spec 051, AC-7: la composición narrada con sus medios del historial, la vista previa y el render.
test('AC-7: elegir violet-night-narrated, llenar, ver la vista previa y renderizar', async ({ page }) => {
  const { calls } = await openApp(page, { replies: motionReplies({ engineReady: true }) });
  await goToMotion(page);

  await pickOption(page, 'Composición', 'violet-night-narrated');
  await pickOption(page, 'Formato', 'Vertical 9:16');
  await page.getByRole('textbox', { name: 'kicker' }).fill('Content Studio');
  await page.getByRole('textbox', { name: /title/ }).fill('Del audio al _video_');
  for (const [group, option] of [['Narración', 'narration #11'], ['Palabras con tiempos', 'transcribe #12'], ['Música', 'music #13']]) {
    const slot = page.getByRole('group', { name: group, exact: true });
    await slot.getByRole('combobox', { name: 'Del historial' }).click();
    await page.getByRole('option', { name: option }).click();
    await expect(slot).toContainText('C:/fake/out/');
  }

  await page.getByRole('button', { name: 'Vista previa' }).click();
  await expect(page.getByRole('img', { name: /^Cuadro / })).toHaveCount(3);

  await page.getByRole('button', { name: 'Renderizar' }).click();
  await expect(page.locator('video')).toHaveAttribute('src', /violet-night-narrated-9x16\.mp4/);

  const posted = calls.filter((call) => call.method === 'POST' && call.path === '/jobs').map((call) => call.body);
  const params = {
    composition: 'violet-night-narrated',
    format: '9x16',
    props: { kicker: 'Content Studio', title: 'Del audio al _video_', beats: [], signature: '' },
    narration: 'C:/fake/out/narration/11/voz.wav',
    words: 'C:/fake/out/transcribe/12/words.json',
    music: 'C:/fake/out/music/13/lofi.wav',
  };
  expect(posted).toEqual([
    { kind: 'motion.still', params: { ...params, frames: [0, 150, 255] } },
    { kind: 'motion.render', params },
  ]);
});
