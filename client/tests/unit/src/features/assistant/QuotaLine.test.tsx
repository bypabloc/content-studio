import { cleanup, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it } from 'vitest';

import { QuotaLine, windowLabel, windowText } from '@/features/assistant/QuotaLine';
import { t } from '@/shared/i18n/t';

afterEach(cleanup);

describe('QuotaLine (spec 058, AC-3)', () => {
  it('muestra cada ventana con su porcentaje, agotada o disponible, y cuándo se supo', () => {
    const quota = {
      windows: [
        { window: 'five_hour', used_percent: 41.6, resets_at: '2026-12-02T17:00:00+00:00', status: null },
        { window: 'seven_day', used_percent: null, resets_at: null, status: 'exhausted' },
        { window: 'custom', used_percent: null, resets_at: null, status: 'allowed' },
      ],
      updated_at: '2026-12-02T16:00:00+00:00',
    };
    render(<QuotaLine quota={quota} />);

    expect(screen.getByText(new RegExp(`^${t('llm.quota.window.five_hour')}: ${t('llm.quota.used', { percent: 42 })}`))).toBeTruthy();
    expect(screen.getByText(`${t('llm.quota.window.seven_day')}: ${t('llm.quota.exhausted')}`)).toBeTruthy();
    expect(windowText(quota.windows[2])).toBe(`custom: ${t('llm.quota.available')}`);
    expect(windowLabel('custom')).toBe('custom');
  });

  it('sin cuota no muestra nada', () => {
    const { container } = render(<QuotaLine quota={null} />);
    expect(container.textContent).toBe('');
  });
});
