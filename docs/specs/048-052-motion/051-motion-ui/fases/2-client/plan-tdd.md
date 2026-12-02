# Spec 051, fase 2: sección Motion

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `051-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-051/` o `tmp/spec-051/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: la sección Motion con su formulario, vista previa y render, y la licencia de Remotion en Motores. **AC**: AC-4, AC-5, AC-6. **Depende de**: fase 1.

## Ciclos TDD

Ordenados por dependencia. La numeración de ciclos es global a la spec; todo AC queda cubierto por al menos un ciclo.

#### Ciclo C4: campos desde el esquema [AC-4]

- **RED**: `client/tests/unit/src/features/motion/schemaFields.test.ts`
  - WHEN un esquema con los seis casos de AC-4 THEN los campos y obligatorios esperados [AC-4].
  - Falla por el motivo esperado, no por setup.
- **GREEN**: `client/src/features/motion/schemaFields.ts`. Verify: `bun run --cwd client test -- schemaFields`.
- **REFACTOR**: ninguno.

#### Ciclo C5: página y sus estados [AC-5]

- **RED**: `client/tests/unit/src/features/motion/MotionPage.test.tsx` con la API simulada como en los demás tests de páginas
  - WHEN cargando, sin motor, con error y con datos THEN cada estado de AC-5; «Vista previa» y «Renderizar» encolan su trabajo con las props del formulario [AC-5].
  - Falla por el motivo esperado, no por setup.
- **GREEN**: `MotionPage.tsx`, `PropsForm.tsx`, `MediaInputs.tsx`, `StillPreview.tsx`, `useMotion.ts`, `app/nav.ts` y los textos de 02 §5. Verify: `bun run --cwd client test -- motion` y `python -m devtools test-runner --type=i18n`.
- **REFACTOR**: si un componente pasa de 300 líneas, se divide por responsabilidad.

#### Ciclo C6: licencia en Motores [AC-6]

- **RED**: `client/tests/unit/src/features/engines/EngineCard.test.tsx::accept_license`
  - WHEN instalar en una receta con `accept_license` THEN abre el diálogo; cancelar no instala; aceptar guarda el setting e instala [AC-6].
  - Falla por el motivo esperado, no por setup.
- **GREEN**: `features/engines/EngineCard.tsx` y `LicenseDialog` (movido a `shared/components` si corresponde). Verify: `bun run --cwd client test -- EngineCard`.
- **REFACTOR**: ninguno.

## Matriz e2e

No aplica.
