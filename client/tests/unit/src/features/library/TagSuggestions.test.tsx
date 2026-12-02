import { cleanup, fireEvent, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';

import { TagSuggestions } from '@/features/library/TagSuggestions';
import { t } from '@/shared/i18n/t';

import { api, calls, renderWith, STATUS } from '../../../assistant-harness';

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe('TagSuggestions (spec 056, AC-6)', () => {
  it('WHEN se sugieren etiquetas THEN cada una se agrega con un clic y desaparece', async () => {
    const fetchMock = api({
      '/llm/status': STATUS,
      'POST /jobs': { id: 3 },
      '/jobs': [{ id: 3, kind: 'llm.library_tags', status: 'done' }],
      '/llm/jobs/3/result': { item_id: 7, tags: ['café'], title: 'Charla' },
      'POST /library/7/tags': ['café'],
    });
    renderWith(<TagSuggestions itemId={7} />, fetchMock);

    fireEvent.click(await screen.findByRole('button', { name: t('llm.button.tags') }));
    expect(await screen.findByText(t('llm.tags.title', { title: 'Charla' }))).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: t('llm.tags.add', { name: 'café' }) }));

    await waitFor(() => expect(screen.getByText(t('llm.tags.none'))).toBeTruthy());
    expect(calls(fetchMock)).toContain('POST /library/7/tags');
  });
});
