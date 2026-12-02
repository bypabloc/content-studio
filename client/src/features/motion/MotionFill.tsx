import { useEffect, useRef, useState } from 'react';

import { AssistantButton } from '@/features/assistant/AssistantButton';
import { useAssistantTask } from '@/features/assistant/useAssistant';
import { UIStack } from '@/shared/components/atoms/UIStack';
import { UITextarea } from '@/shared/components/molecules/UITextarea';
import { t } from '@/shared/i18n/t';

interface Filled {
  composition: string;
  props: Record<string, unknown>;
}

/**
 * «Llenar con IA» (spec 056, AC-5): con lo que cuenta el usuario, `llm.motion_props` propone los textos de la
 * composición y `onFill` los pasa al formulario, una vez por trabajo.
 */
export function MotionFill({ composition, onFill }: { composition: string; onFill: (props: Record<string, unknown>) => void }): React.JSX.Element {
  const task = useAssistantTask<Filled>('llm.motion_props');
  const [brief, setBrief] = useState('');
  const applied = useRef<number | null>(null); // el trabajo cuyas props ya se pasaron al formulario
  useEffect(() => {
    if (task.result && task.jobId !== null && applied.current !== task.jobId) {
      applied.current = task.jobId;
      onFill(task.result.props);
    }
  }, [task.result, task.jobId, onFill]);
  return (
    <UIStack gap="sm">
      <UITextarea label={t('llm.motion.brief')} value={brief} maxLength={4000} onChange={(event) => setBrief(event.target.value)} />
      <AssistantButton
        group="script"
        label={t('llm.button.motion_fill')}
        busy={task.busy}
        error={task.error}
        disabled={!brief.trim()}
        onClick={() => task.run({ composition, text: brief })}
      />
    </UIStack>
  );
}
