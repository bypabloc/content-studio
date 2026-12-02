import { useState } from 'react';

import { UISwitch } from '@/shared/components/atoms/UISwitch';
import { UIStack } from '@/shared/components/atoms/UIStack';
import { UIField } from '@/shared/components/molecules/UIField';
import { UISelect } from '@/shared/components/molecules/UISelect';
import { UITextarea } from '@/shared/components/molecules/UITextarea';
import { t } from '@/shared/i18n/t';

import type { Field, FormValues } from './schemaFields';

function parses(text: string): boolean {
  if (text.trim() === '') return true;
  try {
    JSON.parse(text);
    return true;
  } catch {
    return false;
  }
}

/**
 * Un control por campo del esquema (spec 051, D-3). El nombre visible es el de la prop en el catálogo: es dato de la
 * composición, no texto de la app. Un campo JSON se valida al salir de él.
 */
export function PropsForm({
  fields,
  values,
  onChange,
}: {
  fields: Field[];
  values: FormValues;
  onChange: (name: string, value: string | boolean) => void;
}): React.JSX.Element {
  const [broken, setBroken] = useState<string[]>([]);
  const text = (name: string): string => {
    const value = values[name];
    return typeof value === 'string' ? value : '';
  };

  return (
    <UIStack gap="md">
      {fields.map((field) => {
        if (field.kind === 'boolean') {
          return (
            <UISwitch key={field.name} label={field.name} checked={values[field.name] === true} onChange={(checked) => onChange(field.name, checked)} />
          );
        }
        if (field.kind === 'enum') {
          return (
            <UISelect
              key={field.name}
              label={field.name}
              value={text(field.name)}
              required={field.required}
              options={(field.options ?? []).map((option) => ({ value: option, label: option }))}
              onChange={(value) => onChange(field.name, value)}
            />
          );
        }
        if (field.kind === 'json') {
          return (
            <UITextarea
              key={field.name}
              label={field.name}
              value={text(field.name)}
              rows={3}
              error={broken.includes(field.name) ? t('motion.json_invalid') : undefined}
              onChange={(event) => onChange(field.name, event.target.value)}
              onBlur={(event) => {
                const ok = parses(event.target.value);
                setBroken((current) => (ok ? current.filter((name) => name !== field.name) : [...new Set([...current, field.name])]));
              }}
            />
          );
        }
        return (
          <UIField
            key={field.name}
            label={field.name}
            value={text(field.name)}
            required={field.required}
            type={field.kind === 'number' ? 'number' : 'text'}
            min={field.min}
            max={field.max}
            step={field.integer ? 1 : undefined}
            maxLength={field.maxLength}
            onChange={(event) => onChange(field.name, event.target.value)}
          />
        );
      })}
    </UIStack>
  );
}
