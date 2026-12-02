import { cleanup, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it } from 'vitest';

import { toolLabel } from '@/features/chat/ChatAction';
import { ChatAction } from '@/features/chat/ChatAction';
import { t } from '@/shared/i18n/t';

afterEach(cleanup);

describe('ChatAction (spec 057, AC-7)', () => {
  it('cada herramienta tiene su nombre; una desconocida se muestra tal cual', () => {
    for (const tool of ['studio_narrate', 'studio_transcribe', 'studio_clean_silences', 'studio_convert_media', 'studio_render_motion']) {
      expect(toolLabel(tool)).not.toBe(tool);
    }
    expect(toolLabel('otra')).toBe('otra');
  });

  it('una acción encolada muestra su trabajo y no ofrece ejecutar', () => {
    render(<ChatAction action={{ tool: 'studio_narrate', arguments: { text: 'Hola' }, status: 'queued', job_id: 3 }} busy={false} onRun={() => {}} />);
    expect(screen.getByText(t('chat.action.queued', { id: 3 }))).toBeTruthy();
    expect(screen.queryByRole('button', { name: t('chat.action.run') })).toBeNull();
  });
});
