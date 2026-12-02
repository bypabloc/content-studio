# Spec 056: contexto y decisión

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `NN-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-NN/` o `tmp/spec-NN/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Precondición

```bash
git log origin/dev --merges --oneline | grep -q 'feature/055-auditar-y-diagnosticar' || echo FALLA
```

## 2. Contexto

Las tareas de hoy corrigen lo que el usuario ya escribió. Para crear (un guion desde cero, los textos de un motion o las etiquetas de un archivo) el usuario tiene que salir de la app.

### Hallazgos de la exploración

- **Las reglas del guion son datos**: `prompts.guide_rules()` lee las 22 reglas de `formato-guion.md`; `script_lint.lint` y `estimate_seconds` las miden.
- **El esquema de props de cada composición está en `server/motion/catalog.json`** (`motion/catalog.find`), con `minLength`, `maxLength` y `default`; algunas props son objetos libres (`beats[].props`), que los Structured Outputs estrictos no admiten (`schema.strict`).
- **El client arma el formulario desde ese esquema** (`features/motion/schemaFields.ts`, `CompositionForm`).
- **Las etiquetas son nombres libres** (`library/tags.py`: `add`, `list_tags`) y la transcripción de un ítem está en `transcripts` (`publish.prepare`).

## 3. Solución

- **D-1: validar el guion con el linter** — la regla no se le confía al modelo (spec 021, D-3). Se descarta aceptar cualquier texto porque las cifras rompen la narración.
- **D-2: solo props de texto** — son las que un modelo llena bien y caben en el schema estricto. Se descarta pasar el esquema completo: `strict` falla con objetos libres.
- **D-3: reusar la grafía existente** — evita «Tutorial» y «tutorial» como dos etiquetas. Se descarta crear siempre etiquetas nuevas.
- **D-4: reemplazar con confirmación** — el guion del editor es del usuario.

## 4. Fuera de alcance

- Generar imágenes o miniaturas (la preview de ChatGPT no lo permite).
- Elegir la composición de motion por el usuario con IA (se llena la que eligió).

## 5. Criterios de aceptación

- **AC-1**: WHEN se pide un guion de un tema y D segundos THEN el resultado trae `title`, `text` sin cifras y `estimated_seconds` dentro de ±35 % de D; si no, el cliente reintenta con el motivo.
- **AC-2**: Given una composición del catálogo When se pide `motion_props` con un texto Then el resultado trae solo props de texto o lista de textos del esquema, y cada una cumple su `maxLength` y `minLength`.
- **AC-3**: Given un ítem con transcripción y etiquetas en uso When se pide `library_tags` Then trae de 1 a 6 etiquetas sin repetidas, con la grafía de las existentes, y un `title`.
- **AC-4**: WHEN el usuario escribe un tema en «Escribir con IA» y acepta THEN el editor muestra el guion.
- **AC-5**: WHEN pulsa «Llenar con IA» en Motion THEN los campos de texto del formulario toman los valores propuestos.
- **AC-6**: WHEN pulsa «Sugerir etiquetas» en un ítem THEN ve las sugerencias y al pulsar una se agrega.

## 6. Debe sonar / no debe sonar

No aplica.
