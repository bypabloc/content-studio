import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { SuggestedSpans } from '@/features/recording/SuggestedSpans';
import { t } from '@/shared/i18n/t';

afterEach(cleanup);

const SPAN = { start: 3.04, end: 13.06, text: 'hoy hablamos de cine', score: 0.8 };

describe('SuggestedSpans (spec 047, AC-6)', () => {
  it('pulsar «Sugerir tramos» pide la sugerencia', () => {
    const suggest = vi.fn();
    render(<SuggestedSpans suggest={suggest} state="idle" spans={[]} onPick={() => {}} />);

    fireEvent.click(screen.getByRole('button', { name: t('voices.import.suggest') }));

    expect(suggest).toHaveBeenCalledTimes(1);
  });

  it('mientras transcribe lo dice y no deja pedir otra vez', () => {
    render(<SuggestedSpans suggest={() => {}} state="running" spans={[]} onPick={() => {}} />);

    expect(screen.getByText(t('voices.import.suggesting'))).toBeTruthy();
    expect((screen.getByRole('button', { name: t('voices.import.suggest') }) as HTMLButtonElement).disabled).toBe(true);
  });

  it('dice si falló o si no hay tramos', () => {
    const { rerender } = render(<SuggestedSpans suggest={() => {}} state="error" spans={[]} onPick={() => {}} />);
    expect(screen.getByText(t('voices.import.suggest_error'))).toBeTruthy();

    rerender(<SuggestedSpans suggest={() => {}} state="done" spans={[]} onPick={() => {}} />);
    expect(screen.getByText(t('voices.import.suggest_none'))).toBeTruthy();
  });

  it('cada tramo muestra su texto y elegirlo lo devuelve', () => {
    const onPick = vi.fn();
    render(<SuggestedSpans suggest={() => {}} state="done" spans={[SPAN]} onPick={onPick} />);

    expect(screen.getByText('hoy hablamos de cine')).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: t('voices.import.span_label', { start: '3', end: '13.1' }) }));

    expect(onPick).toHaveBeenCalledWith(SPAN);
  });
});
