import { useState } from 'react';

import { AssistantButton } from '@/features/assistant/AssistantButton';
import { useAssistantStatus, useAssistantTask } from '@/features/assistant/useAssistant';
import { UIButton } from '@/shared/components/atoms/UIButton';
import { UICard } from '@/shared/components/atoms/UICard';
import { UIStack } from '@/shared/components/atoms/UIStack';
import { UIText } from '@/shared/components/atoms/UIText';
import { UIField } from '@/shared/components/molecules/UIField';
import { UITextarea } from '@/shared/components/molecules/UITextarea';
import { UIDialog } from '@/shared/components/organisms/UIDialog';
import { t } from '@/shared/i18n/t';

export interface Draft {
  title: string;
  text: string;
  estimated_seconds: number;
  issues: number;
}

/**
 * «Escribir con IA» (spec 056, AC-4): un diálogo con el tema, la duración y las indicaciones encola
 * `llm.script_draft`; «Usar este guion» reemplaza el del editor (con confirmación si había texto).
 */
export function ScriptDraft({ text, style, onChange }: { text: string; style?: string; onChange: (text: string) => void }): React.JSX.Element | null {
  const status = useAssistantStatus();
  const task = useAssistantTask<Draft>('llm.script_draft');
  const [open, setOpen] = useState(false);
  const [topic, setTopic] = useState('');
  const [duration, setDuration] = useState('60');
  const [notes, setNotes] = useState('');
  if (!status.data?.enabled) return null;
  const seconds = Number(duration);
  const valid = topic.trim() !== '' && seconds >= 15 && seconds <= 600;
  const use = (draft: Draft) => {
    if (text.trim() && !window.confirm(t('llm.draft.replace_confirm'))) return;
    onChange(draft.text);
    setOpen(false);
  };
  return (
    <>
      <UIButton variant="secondary" icon="bot" className="self-start" onClick={() => setOpen(true)}>
        {t('llm.button.draft')}
      </UIButton>
      <UIDialog open={open} onOpenChange={setOpen} title={t('llm.draft.title')} closeLabel={t('ui.dialog.close')}>
        <UIStack gap="md">
          <UIField label={t('llm.draft.topic')} value={topic} maxLength={500} onChange={(event) => setTopic(event.target.value)} />
          <UIField label={t('llm.draft.duration')} type="number" min={15} max={600} value={duration} onChange={(event) => setDuration(event.target.value)} />
          <UITextarea label={t('llm.draft.notes')} value={notes} maxLength={1000} onChange={(event) => setNotes(event.target.value)} />
          <AssistantButton
            group="script"
            label={t('llm.draft.generate')}
            busy={task.busy}
            error={task.error}
            disabled={!valid}
            onClick={() => task.run({ topic, duration: seconds, ...(notes.trim() ? { notes } : {}), ...(style ? { style } : {}) })}
          />
          {task.result ? (
            <UICard>
              <UIStack gap="sm" role="region" aria-label={t('llm.draft.title')}>
                <UIText variant="subtitle">{t('llm.draft.preview', { title: task.result.title, seconds: task.result.estimated_seconds })}</UIText>
                <UIText variant="body" className="whitespace-pre-wrap">
                  {task.result.text}
                </UIText>
                <UIButton className="self-start" onClick={() => task.result && use(task.result)}>
                  {t('llm.draft.use')}
                </UIButton>
              </UIStack>
            </UICard>
          ) : null}
        </UIStack>
      </UIDialog>
    </>
  );
}
