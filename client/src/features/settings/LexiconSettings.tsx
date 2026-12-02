import { useState } from 'react';
import { UIButton } from '@/shared/components/atoms/UIButton';
import { UIStack } from '@/shared/components/atoms/UIStack';
import { UIText } from '@/shared/components/atoms/UIText';
import { UIField } from '@/shared/components/molecules/UIField';
import { useSetting } from '@/shared/hooks/useSetting';
import { t } from '@/shared/i18n/t';

/** El ajuste que lee el server al encolar una narración (spec 054, D-1): `{palabra: lectura}`. */
export const LEXICON_SETTING = 'narration.lexicon';

/**
 * «Pronunciación» (spec 054, AC-5): cómo se lee cada palabra (una sigla, un nombre propio, un anglicismo) en todas las
 * narraciones. Se agrega con la palabra y su lectura, y se quita de a una.
 */
export function LexiconSettings(): React.JSX.Element {
  const [lexicon, setLexicon] = useSetting<Record<string, string>>(LEXICON_SETTING, {});
  const [word, setWord] = useState('');
  const [reading, setReading] = useState('');
  const entries = Object.entries(lexicon);
  const ready = word.trim() !== '' && reading.trim() !== '';

  const add = () => {
    if (!ready) return;
    setLexicon({ ...lexicon, [word.trim()]: reading.trim() });
    setWord('');
    setReading('');
  };
  const remove = (key: string) => setLexicon(Object.fromEntries(entries.filter(([entry]) => entry !== key)));

  return (
    <UIStack gap="md">
      <UIText variant="heading">{t('settings.lexicon.title')}</UIText>
      <UIText variant="caption">{t('settings.lexicon.help')}</UIText>
      {entries.length === 0 ? <UIText variant="caption">{t('settings.lexicon.empty')}</UIText> : null}
      {entries.map(([entry, spoken]) => (
        <UIStack key={entry} direction="row" align="center" gap="sm">
          <UIText>{t('settings.lexicon.entry', { word: entry, reading: spoken })}</UIText>
          <UIButton variant="ghost" icon="trash-2" onClick={() => remove(entry)}>
            {t('settings.lexicon.remove', { word: entry })}
          </UIButton>
        </UIStack>
      ))}
      <UIStack direction="row" align="end" gap="sm">
        <UIField label={t('settings.lexicon.word')} value={word} onChange={(event) => setWord(event.target.value)} />
        <UIField label={t('settings.lexicon.reading')} value={reading} onChange={(event) => setReading(event.target.value)} />
        <UIButton variant="secondary" icon="plus" disabled={!ready} onClick={add}>
          {t('settings.lexicon.add')}
        </UIButton>
      </UIStack>
    </UIStack>
  );
}
