import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, describe, expect, it, vi } from 'vitest';

import { PropsForm } from '@/features/motion/PropsForm';
import type { Field } from '@/features/motion/schemaFields';
import { t } from '@/shared/i18n/t';

const fields: Field[] = [
  { name: 'title', kind: 'string', required: true, fallback: 'Hola', maxLength: 60 },
  { name: 'count', kind: 'number', required: false, fallback: 3, min: 0, max: 10, integer: true },
  { name: 'dark', kind: 'boolean', required: false, fallback: true },
  { name: 'beats', kind: 'json', required: false, fallback: [] },
  { name: 'mood', kind: 'enum', required: false, fallback: 'calm', options: ['calm', 'loud'] },
];

afterEach(() => {
  cleanup();
  vi.clearAllMocks();
});

describe('PropsForm (spec 051, AC-4)', () => {
  it('WHEN the schema has text, number, switch and JSON fields THEN each has its control and reports changes', () => {
    const onChange = vi.fn();
    render(<PropsForm fields={fields} values={{ title: 'Hola', count: '3', dark: true, beats: '[]' }} onChange={onChange} />);

    const title = screen.getByRole('textbox', { name: /title/ });
    expect(title.getAttribute('maxlength')).toBe('60');
    expect(title.hasAttribute('required')).toBe(true);
    const count = screen.getByRole('spinbutton', { name: /count/ });
    expect([count.getAttribute('min'), count.getAttribute('max'), count.getAttribute('step')]).toEqual(['0', '10', '1']);
    fireEvent.change(title, { target: { value: 'Otro' } });
    fireEvent.click(screen.getByRole('switch', { name: /dark/ }));

    expect(onChange).toHaveBeenCalledWith('title', 'Otro');
    expect(onChange).toHaveBeenCalledWith('dark', false);
  });

  it('WHEN an option is picked or the JSON is edited THEN the change is reported', async () => {
    const onChange = vi.fn();
    render(<PropsForm fields={fields} values={{ title: 'Hola', count: '', dark: false, beats: '', mood: 'calm' }} onChange={onChange} />);

    fireEvent.change(screen.getByRole('textbox', { name: /beats/ }), { target: { value: '[]' } });
    const user = userEvent.setup();
    await user.click(screen.getByRole('combobox', { name: /mood/ }));
    await user.click(await screen.findByRole('option', { name: 'loud' }));

    expect(onChange).toHaveBeenCalledWith('beats', '[]');
    expect(onChange).toHaveBeenCalledWith('mood', 'loud');
  });

  it('WHEN a JSON field loses focus with invalid JSON THEN it shows the error until it is fixed', () => {
    const { rerender } = render(<PropsForm fields={fields} values={{ title: 'Hola', count: '', dark: false, beats: '[{' }} onChange={vi.fn()} />);

    fireEvent.blur(screen.getByRole('textbox', { name: /beats/ }));
    expect(screen.getByText(t('motion.json_invalid'))).toBeTruthy();

    rerender(<PropsForm fields={fields} values={{ title: 'Hola', count: '', dark: false, beats: '[]' }} onChange={vi.fn()} />);
    fireEvent.blur(screen.getByRole('textbox', { name: /beats/ }));
    expect(screen.queryByText(t('motion.json_invalid'))).toBeNull();
  });
});
