import { open } from '@tauri-apps/plugin-dialog';

import { useApi } from '@/shared/api/context';
import { UIButton } from '@/shared/components/atoms/UIButton';
import { UIStack } from '@/shared/components/atoms/UIStack';
import { UIText } from '@/shared/components/atoms/UIText';
import { type JobRow, UIJobPicker } from '@/shared/components/molecules/UIJobPicker';
import { t } from '@/shared/i18n/t';

export type MediaKey = 'narration' | 'words' | 'music';
export type Media = Partial<Record<MediaKey, string>>;

// Cada medio sale de los trabajos que lo dejan: la narración, las palabras con tiempos de la transcripción y la música.
const SOURCES: Record<MediaKey, { kinds: string[]; extensions: string[] }> = {
  narration: { kinds: ['narration'], extensions: ['wav', 'mp3', 'flac', 'm4a'] },
  words: { kinds: ['transcribe'], extensions: ['json'] },
  music: { kinds: ['music'], extensions: ['wav', 'mp3', 'flac', 'm4a'] },
};

const suffixOf = (path: string): string => path.slice(path.lastIndexOf('.') + 1).toLowerCase();

/** Los medios que pide una composición con audio (spec 050): narración, palabras y música, desde el historial o un archivo. */
export function MediaInputs({ value, onChange }: { value: Media; onChange: (next: Media) => void }): React.JSX.Element {
  const api = useApi();
  // Las claves van escritas enteras para que la etapa i18n las vea como usadas.
  const titles: Record<MediaKey, string> = {
    narration: t('motion.media.narration'),
    words: t('motion.media.words'),
    music: t('motion.media.music'),
  };
  const set = (key: MediaKey, path: string) => onChange({ ...value, [key]: path });

  async function pickFile(key: MediaKey): Promise<void> {
    const chosen = await open({ multiple: false, filters: [{ name: titles[key], extensions: SOURCES[key].extensions }] });
    if (typeof chosen === 'string') set(key, chosen);
  }

  async function pickJob(key: MediaKey, job: JobRow): Promise<void> {
    const outputs = await api.get<string[]>(`/jobs/${job.id}/outputs`);
    const match = outputs.find((path) => SOURCES[key].extensions.includes(suffixOf(path)));
    if (match) set(key, match);
  }

  return (
    <UIStack gap="md">
      {(Object.keys(SOURCES) as MediaKey[]).map((key) => (
        <UIStack key={key} gap="xs" aria-label={titles[key]} role="group">
          <UIText variant="heading">{titles[key]}</UIText>
          {value[key] ? <UIText variant="caption">{value[key]}</UIText> : null}
          <UIStack direction="row" gap="sm" align="end" className="flex-wrap">
            <UIJobPicker kinds={SOURCES[key].kinds} label={t('motion.media.history')} onPick={(job) => void pickJob(key, job)} />
            <UIButton variant="secondary" onClick={() => void pickFile(key)}>
              {t('motion.media.file')}
            </UIButton>
          </UIStack>
        </UIStack>
      ))}
    </UIStack>
  );
}
