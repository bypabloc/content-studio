# Spec 056, fase 2: client

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `NN-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-NN/` o `tmp/spec-NN/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: los tres botones. **AC**: AC-4, AC-5, AC-6. **Depende de**: F1.

## Ciclos TDD

#### Ciclo C4: `ScriptDraft` [AC-4]

- **RED**: `client/tests/unit/src/features/narration/ScriptDraft.test.tsx`; e2e `happy-script-draft`.
- **GREEN**: `features/narration/ScriptDraft.tsx` (diálogo con tema y duración, vista previa y «Usar este guion»).

#### Ciclo C5: `MotionFill` [AC-5]

- **RED**: `client/tests/unit/src/features/motion/MotionFill.test.tsx`; e2e `happy-motion-props`.
- **GREEN**: `features/motion/MotionFill.tsx` en `CompositionForm`: llama a `setValues` con las props propuestas.

#### Ciclo C6: `TagSuggestions` [AC-6]

- **RED**: `client/tests/unit/src/features/library/TagSuggestions.test.tsx`; e2e `happy-library-tags`.
- **GREEN**: `features/library/TagSuggestions.tsx` en `ItemOrganize`.

## Matriz e2e

| Archivo | Recorre | AC |
| :--- | :--- | :--- |
| `tests/e2e/narration/happy-script-draft.e2e.ts` | open write with AI, type a topic, use the script | AC-4 |
| `tests/e2e/motion/happy-motion-props.e2e.ts` | fill with AI, the title field changes | AC-5 |
| `tests/e2e/library/happy-library-tags.e2e.ts` | suggest tags, add one | AC-6 |
