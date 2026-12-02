import { cleanup, fireEvent, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';

import { MotionFill } from '@/features/motion/MotionFill';
import { t } from '@/shared/i18n/t';

import { api, renderWith, STATUS } from '../../../assistant-harness';

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe('MotionFill (spec 056, AC-5)', () => {
  it('WHEN se llena con IA THEN onFill recibe las props una sola vez', async () => {
    const onFill = vi.fn();
    const fetchMock = api({
      '/llm/status': STATUS,
      'POST /jobs': { id: 4 },
      '/jobs': [{ id: 4, kind: 'llm.motion_props', status: 'done' }],
      '/llm/jobs/4/result': { composition: 'demo', props: { title: 'Hola' } },
    });
    renderWith(<MotionFill composition="demo" onFill={onFill} />, fetchMock);

    fireEvent.change(await screen.findByRole('textbox', { name: t('llm.motion.brief') }), { target: { value: 'café' } });
    fireEvent.click(await screen.findByRole('button', { name: t('llm.button.motion_fill') }));

    await waitFor(() => expect(onFill).toHaveBeenCalledWith({ title: 'Hola' }));
    expect(onFill).toHaveBeenCalledTimes(1);
  });
});
