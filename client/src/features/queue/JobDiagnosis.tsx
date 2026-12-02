import { useState } from 'react';

import { AssistantButton } from '@/features/assistant/AssistantButton';
import { useAssistantStatus, useAssistantTask } from '@/features/assistant/useAssistant';
import { UIStack } from '@/shared/components/atoms/UIStack';
import { UIText } from '@/shared/components/atoms/UIText';
import { UIIconButton } from '@/shared/components/molecules/UIIconButton';
import { UIDialog } from '@/shared/components/organisms/UIDialog';
import { t } from '@/shared/i18n/t';

export interface Diagnosis {
  cause: string;
  steps: string[];
  retry: boolean;
  job_id: number;
}

/** La causa, los pasos numerados y si reintentar así sirve. */
function DiagnosisResult({ diagnosis }: { diagnosis: Diagnosis }): React.JSX.Element {
  return (
    <UIStack gap="sm" role="region" aria-label={t('queue.diagnose.cause')}>
      <UIText variant="subtitle">{t('queue.diagnose.cause')}</UIText>
      <UIText variant="body">{diagnosis.cause}</UIText>
      <UIText variant="subtitle">{t('queue.diagnose.steps')}</UIText>
      {diagnosis.steps.map((step, index) => (
        <UIText key={step} variant="body">
          {`${index + 1}. ${step}`}
        </UIText>
      ))}
      <UIText variant="caption">{diagnosis.retry ? t('queue.diagnose.retry_yes') : t('queue.diagnose.retry_no')}</UIText>
    </UIStack>
  );
}

/**
 * «Diagnosticar» en un trabajo con error (spec 055, AC-5): abre un diálogo donde `llm.job_diagnose` explica la causa
 * y qué hacer. Con el asistente apagado no aparece.
 */
export function JobDiagnosis({ jobId }: { jobId: number }): React.JSX.Element | null {
  const status = useAssistantStatus();
  const [open, setOpen] = useState(false);
  const task = useAssistantTask<Diagnosis>('llm.job_diagnose');
  if (!status.data?.enabled) return null;
  return (
    <>
      <UIIconButton icon="circle-help" label={t('queue.diagnose')} onClick={() => setOpen(true)} />
      <UIDialog open={open} onOpenChange={setOpen} title={t('queue.diagnose.title', { id: jobId })} closeLabel={t('ui.dialog.close')}>
        <UIStack gap="md">
          <AssistantButton
            group="general"
            label={t('llm.button.diagnose')}
            busy={task.busy}
            error={task.error}
            onClick={() => task.run({ job_id: jobId })}
          />
          {task.result ? <DiagnosisResult diagnosis={task.result} /> : null}
        </UIStack>
      </UIDialog>
    </>
  );
}
