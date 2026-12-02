import { describe, expect, it } from 'vitest';

import { fromProps, initialValues, schemaFields, toProps } from '@/features/motion/schemaFields';

const schema = {
  type: 'object',
  required: ['count'],
  properties: {
    title: { type: 'string', minLength: 1, maxLength: 60, default: 'Hola' },
    count: { type: 'integer', minimum: 0, maximum: 10, default: 3 },
    dark: { type: 'boolean', default: true },
    mood: { type: 'string', enum: ['calm', 'loud'], default: 'calm' },
    keywords: { type: 'array', items: { type: 'string' }, default: ['uno'] },
    beats: { type: 'array', items: { type: 'object' }, default: [] },
    note: { type: 'string', maxLength: 40 },
  },
};

describe('schemaFields (spec 051, AC-4)', () => {
  it('WHEN a schema has string, number with limits, boolean, enum, string[] and a nested value THEN one field of each kind', () => {
    const fields = schemaFields(schema);

    expect(fields.map((field) => [field.name, field.kind, field.required])).toEqual([
      ['title', 'string', true],
      ['count', 'number', true],
      ['dark', 'boolean', false],
      ['mood', 'enum', false],
      ['keywords', 'list', false],
      ['beats', 'json', false],
      ['note', 'string', false],
    ]);
    expect(fields[0]).toMatchObject({ maxLength: 60 });
    expect(fields[1]).toMatchObject({ min: 0, max: 10, integer: true });
    expect(fields[3]).toMatchObject({ options: ['calm', 'loud'] });
  });

  it('WHEN the form starts THEN each field has its default, and toProps gives the typed props back', () => {
    const fields = schemaFields(schema);
    const values = initialValues(fields);

    expect(values).toEqual({ title: 'Hola', count: '3', dark: true, mood: 'calm', keywords: 'uno', beats: '[]', note: '' });
    expect(toProps(fields, { ...values, keywords: 'uno, dos ,, tres', beats: '[{"component": "Stamp"}]' })).toEqual({
      props: {
        title: 'Hola',
        count: 3,
        dark: true,
        mood: 'calm',
        keywords: ['uno', 'dos', 'tres'],
        beats: [{ component: 'Stamp' }],
        note: '',
      },
      invalid: [],
    });
  });

  it('WHEN a JSON field does not parse or a required text is empty THEN toProps lists them as invalid', () => {
    const fields = schemaFields(schema);

    expect(toProps(fields, { ...initialValues(fields), beats: '[{', title: ' ' }).invalid).toEqual(['title', 'beats']);
  });

  it('WHEN there are no properties THEN there are no fields', () => {
    expect(schemaFields({ type: 'object' })).toEqual([]);
  });
});


describe('fromProps (spec 056, AC-5)', () => {
  it('escribe textos y listas propuestos como los muestra el formulario; ignora lo demás', () => {
    const fields = schemaFields({
      properties: { title: { type: 'string' }, keywords: { type: 'array', items: { type: 'string' } }, n: { type: 'number' } },
    });
    expect(fromProps(fields, { title: 'Hola', keywords: ['a', 'b'], n: 3, extra: 'x' })).toEqual({ title: 'Hola', keywords: 'a, b' });
    expect(fromProps(fields, { title: 5 })).toEqual({});
  });
});
