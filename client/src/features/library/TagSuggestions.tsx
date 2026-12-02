import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';

import { AssistantButton } from '@/features/assistant/AssistantButton';
import { useAssistantTask } from '@/features/assistant/useAssistant';
import { useApi } from '@/shared/api/context';
import { UIButton } from '@/shared/components/atoms/UIButton';
import { UIStack } from '@/shared/components/atoms/UIStack';
import { UIText } from '@/shared/components/atoms/UIText';
import { toast } from '@/shared/components/molecules/UIToast';
import { t } from '@/shared/i18n/t';

interface Suggested {
  item_id: number;
  tags: string[];
  title: string;
}

/** «Sugerir etiquetas» (spec 056, AC-6): `llm.library_tags` propone etiquetas; cada una se agrega con un clic. */
export function TagSuggestions({ itemId }: { itemId: number }): React.JSX.Element {
  const api = useApi();
  const queryClient = useQueryClient();
  const task = useAssistantTask<Suggested>('llm.library_tags');
  const [added, setAdded] = useState<string[]>([]);
  const add = useMutation({
    mutationFn: (name: string) => api.post(`/library/${itemId}/tags`, { name }),
    onSuccess: (_, name) => {
      setAdded((current) => [...current, name]);
      void queryClient.invalidateQueries({ queryKey: ['library'] });
    },
    onError: (error: Error) => toast.error(error.message),
  });
  const pending = (task.result?.tags ?? []).filter((name) => !added.includes(name));
  return (
    <UIStack gap="sm">
      <AssistantButton
        group="general"
        label={t('llm.button.tags')}
        busy={task.busy}
        error={task.error}
        onClick={() => {
          setAdded([]);
          task.run({ item_id: itemId });
        }}
      />
      {task.result ? (
        <UIStack gap="sm" role="region" aria-label={t('llm.button.tags')}>
          <UIText variant="caption">{t('llm.tags.title', { title: task.result.title })}</UIText>
          {pending.length === 0 ? <UIText variant="caption">{t('llm.tags.none')}</UIText> : null}
          <UIStack direction="row" gap="sm" className="flex-wrap">
            {pending.map((name) => (
              <UIButton key={name} variant="secondary" icon="plus" onClick={() => add.mutate(name)}>
                {t('llm.tags.add', { name })}
              </UIButton>
            ))}
          </UIStack>
        </UIStack>
      ) : null}
    </UIStack>
  );
}
