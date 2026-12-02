/**
 * Campos del formulario de props desde el esquema JSON del catálogo (spec 051, D-3): texto, número, interruptor,
 * lista de opciones y lista de textos; lo demás (objetos, listas de objetos) es un campo JSON que se valida al salir.
 */

export type FieldKind = 'string' | 'number' | 'boolean' | 'enum' | 'list' | 'json';

export interface Field {
  name: string;
  kind: FieldKind;
  required: boolean;
  fallback: unknown;
  maxLength?: number;
  min?: number;
  max?: number;
  integer?: boolean;
  options?: string[];
}

/** Lo que guarda el formulario: textos para lo que se escribe y booleanos para los interruptores. */
export type FormValues = Record<string, string | boolean>;

interface PropSchema {
  type?: string;
  enum?: unknown[];
  items?: { type?: string };
  default?: unknown;
  minLength?: number;
  maxLength?: number;
  minimum?: number;
  maximum?: number;
}

function kindOf(prop: PropSchema): FieldKind {
  if (Array.isArray(prop.enum)) return 'enum';
  if (prop.type === 'string') return 'string';
  if (prop.type === 'number' || prop.type === 'integer') return 'number';
  if (prop.type === 'boolean') return 'boolean';
  if (prop.type === 'array' && prop.items?.type === 'string') return 'list';
  return 'json';
}

export function schemaFields(schema: unknown): Field[] {
  const root = (schema ?? {}) as { properties?: Record<string, PropSchema>; required?: string[] };
  const required = new Set(root.required ?? []);
  return Object.entries(root.properties ?? {}).map(([name, prop]) => {
    const kind = kindOf(prop);
    const field: Field = {
      name,
      kind,
      required: required.has(name) || (kind === 'string' && (prop.minLength ?? 0) > 0),
      fallback: prop.default,
    };
    if (prop.maxLength !== undefined) field.maxLength = prop.maxLength;
    if (kind === 'number') {
      if (prop.minimum !== undefined) field.min = prop.minimum;
      if (prop.maximum !== undefined) field.max = prop.maximum;
      field.integer = prop.type === 'integer';
    }
    if (kind === 'enum') field.options = (prop.enum ?? []).map(String);
    return field;
  });
}

/** Los valores iniciales: el `default` de cada propiedad escrito como lo muestra su control. */
export function initialValues(fields: Field[]): FormValues {
  const values: FormValues = {};
  for (const field of fields) {
    const value = field.fallback;
    if (field.kind === 'boolean') values[field.name] = value === true;
    else if (field.kind === 'list') values[field.name] = Array.isArray(value) ? value.join(', ') : '';
    else if (field.kind === 'json') values[field.name] = value === undefined ? '' : JSON.stringify(value);
    else values[field.name] = value === undefined || value === null ? '' : String(value);
  }
  return values;
}

/** Las props que propone el asistente (spec 056) escritas como las muestra el formulario: textos y listas. */
export function fromProps(fields: Field[], props: Record<string, unknown>): FormValues {
  const values: FormValues = {};
  for (const field of fields) {
    const value = props[field.name];
    if (field.kind === 'string' && typeof value === 'string') values[field.name] = value;
    else if (field.kind === 'list' && Array.isArray(value)) values[field.name] = value.map(String).join(', ');
  }
  return values;
}

/**
 * Las props con su tipo para el trabajo y los campos inválidos (un JSON que no se lee o un texto obligatorio vacío). Un
 * número, una lista o un JSON vacíos no se envían: la composición usa su valor por defecto.
 */
export function toProps(fields: Field[], values: FormValues): { props: Record<string, unknown>; invalid: string[] } {
  const props: Record<string, unknown> = {};
  const invalid: string[] = [];
  for (const field of fields) {
    const value = values[field.name];
    if (field.kind === 'boolean') {
      props[field.name] = value === true;
      continue;
    }
    const text = typeof value === 'string' ? value.trim() : '';
    if (text === '' && field.kind !== 'string') continue;
    if (field.kind === 'number') props[field.name] = Number(text);
    else if (field.kind === 'list') props[field.name] = text.split(',').map((item) => item.trim()).filter(Boolean);
    else if (field.kind === 'json') {
      try {
        props[field.name] = JSON.parse(text);
      } catch {
        invalid.push(field.name);
      }
    } else if (field.required && text === '') invalid.push(field.name);
    else props[field.name] = typeof value === 'string' ? value : '';
  }
  return { props, invalid };
}
