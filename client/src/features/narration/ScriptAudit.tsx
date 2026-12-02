import { AssistantButton } from '@/features/assistant/AssistantButton';
import { useAssistantTask } from '@/features/assistant/useAssistant';
import { UIBadge } from '@/shared/components/atoms/UIBadge';
import { UICard } from '@/shared/components/atoms/UICard';
import { UIStack } from '@/shared/components/atoms/UIStack';
import { UIText } from '@/shared/components/atoms/UIText';
import { t } from '@/shared/i18n/t';

export interface AuditFinding {
  index: number;
  kind: string;
  severity: 'info' | 'warn';
  text: string;
}

export interface Audit {
  summary: string;
  score: number;
  hook: string;
  findings: AuditFinding[];
  estimated_seconds: number;
  paragraphs: number;
}

/** El nombre de cada tipo de hallazgo, escrito entero para que la etapa i18n lo vea usado. */
export function kindLabel(kind: string): string {
  const labels: Record<string, string> = {
    hook: t('llm.audit.kind.hook'),
    clarity: t('llm.audit.kind.clarity'),
    pacing: t('llm.audit.kind.pacing'),
    structure: t('llm.audit.kind.structure'),
    claim: t('llm.audit.kind.claim'),
    length: t('llm.audit.kind.length'),
    tone: t('llm.audit.kind.tone'),
  };
  return labels[kind] ?? kind;
}

/** El informe: nota, duración estimada, resumen, gancho y un hallazgo por tarjeta con su párrafo. */
export function AuditReport({ audit }: { audit: Audit }): React.JSX.Element {
  return (
    <UIStack role="region" aria-label={t('llm.audit.title')} gap="md">
      <UIText variant="subtitle">{t('llm.audit.title')}</UIText>
      <UIStack direction="row" gap="sm" className="flex-wrap">
        <UIBadge tone="brand">{t('llm.audit.score', { score: audit.score })}</UIBadge>
        <UIBadge>{t('llm.audit.duration', { seconds: audit.estimated_seconds })}</UIBadge>
      </UIStack>
      <UIText variant="body">{audit.summary}</UIText>
      <UIText variant="caption">{t('llm.audit.hook', { text: audit.hook })}</UIText>
      {audit.findings.length === 0 ? <UIText variant="caption">{t('llm.audit.empty')}</UIText> : null}
      {audit.findings.map((finding, position) => (
        <UICard key={`${finding.index}-${position}`}>
          <UIStack gap="sm">
            <UIStack direction="row" gap="sm" className="flex-wrap">
              <UIBadge>{t('llm.audit.paragraph', { number: finding.index + 1 })}</UIBadge>
              <UIBadge tone={finding.severity === 'warn' ? 'danger' : 'neutral'}>{kindLabel(finding.kind)}</UIBadge>
            </UIStack>
            <UIText variant="body">{finding.text}</UIText>
          </UIStack>
        </UICard>
      ))}
    </UIStack>
  );
}

/** «Auditar con IA» (spec 055, AC-4): encola `llm.script_audit` y muestra el informe; el guion no cambia. */
export function ScriptAudit({ text, style }: { text: string; style?: string }): React.JSX.Element {
  const task = useAssistantTask<Audit>('llm.script_audit');
  return (
    <>
      <AssistantButton
        group="script"
        label={t('llm.button.audit')}
        busy={task.busy}
        error={task.error}
        disabled={!text.trim()}
        onClick={() => task.run(style ? { text, style } : { text })}
      />
      {task.result ? <AuditReport key={task.jobId} audit={task.result} /> : null}
    </>
  );
}
