# Spec 051, fase 3: e2e y app-check

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `051-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-051/` o `tmp/spec-051/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: el flujo de la sección queda cubierto por e2e y un escenario de `app-check`. **AC**: AC-7, AC-8. **Depende de**: fase 2.

## Ciclos TDD

Ordenados por dependencia. La numeración de ciclos es global a la spec; todo AC queda cubierto por al menos un ciclo.

Sin ciclos de server. Las pruebas se escriben aquí y corren en la verificación final (el `pre-push` corre `e2e` si cambia el client).

## Matriz e2e

| Archivo | Recorre | AC |
| :--- | :--- | :--- |
| `tests/e2e/motion/happy-preview-render.e2e.ts` | open #/motion, pick violet-night-narrated and 9x16, fill kicker and title, pick narration, words and music, preview shows 3 images, render queues a job and the result shows a video | AC-7 |
| `tests/e2e/motion/neg-engine-missing.e2e.ts` | engine_ready false shows the notice, the button goes to #/engines | AC-7 |
| `tests/e2e/app-check/051-motion.check.ts` | real app: open Motion in light and dark, screenshot the form | AC-8 |
