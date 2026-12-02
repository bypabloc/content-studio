# Spec 051: sección Motion en la app

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `051-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-051/` o `tmp/spec-051/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

| Campo | Valor |
| :--- | :--- |
| Tipo | feature |
| Escala | Large (11+ archivos) |
| Rama | `feature/051-motion-ui` desde `origin/dev`, en `../content-studio-worktrees/051-motion-ui/` |
| Depende de | `048-motion-base` y `050-motion-audio` (comprobadas en la Precondición de 01) |
| Origen | Pedido del usuario |

## Objetivo

Que quien no usa el CLI arme un video de motion desde la app: elige composición y formato, llena un formulario generado desde su esquema, toma narración, palabras y música de sus salidas, ve cuadros fijos de vista previa y lo manda a la cola; si falta el motor, lo instala aceptando la licencia de Remotion.

## Cuándo leer cada archivo

| Archivo | Qué trae | Cuándo leer |
| :--- | :--- | :--- |
| [01-contexto-y-decision.md](01-contexto-y-decision.md) | Precondición, hallazgos, decisiones, AC | Primero |
| [02-diseno.md](02-diseno.md) | API, `motion.still`, caché del bundle, pantalla, textos | Antes de la primera fase |
| [fases/1-server/](fases/1-server/plan-tdd.md) | Caché del bundle, `motion.still`, ruta de composiciones | Al implementar la fase 1 |
| [fases/2-client/](fases/2-client/plan-tdd.md) | Formulario, página y licencia | Al implementar la fase 2 |
| [fases/3-e2e/](fases/3-e2e/plan-tdd.md) | e2e y escenario de `app-check` | Al implementar la fase 3 |
| [03-verificacion-final.md](03-verificacion-final.md) | Batería, app real, cierre | Con todos los commits hechos |

## Estado por fase

| Fase | Qué | Ciclos | AC | Commit | Estado |
| :--- | :--- | :--- | :--- | :--- | :--- |
| F1 | [Server](fases/1-server/plan-tdd.md) | C1, C2, C3 | AC-1, AC-2, AC-3 | 7d01c9ae | IMP |
| F2 | [Client](fases/2-client/plan-tdd.md) | C4, C5, C6 | AC-4, AC-5, AC-6 | e9529f43 | IMP |
| F3 | [e2e y app-check](fases/3-e2e/plan-tdd.md) | - | AC-7, AC-8 | 708f0456 | IMP |
| FV | [Verificación final](03-verificacion-final.md) | - | todos | - | PEN |

## Decisiones cerradas (no reabrir)

1. **D-1**: la vista previa son cuadros fijos renderizados en el server (`motion.still`), no `@remotion/player` en el client: el instalador no distribuye Remotion (048, D-1).
2. **D-2**: el bundle de webpack se cachea en la carpeta del motor con la clave sha256 de `server/motion/src/` y del lock.
3. **D-3**: el formulario sale del esquema JSON de `catalog.json` con los tipos `string`, `number`, `boolean`, `enum` y `string[]`; lo demás, un campo JSON validado.
4. **D-4**: la licencia se acepta desde Motores con el `LicenseDialog` que ya usa Narración.
5. **D-5**: la sección va en el grupo «Generar» de `nav.ts`, después de Música.

## Reglas críticas

- Solo lo que piden los AC; nada de «Fuera de alcance».
- Datos con TanStack Query por `shared/api/client.ts`; ningún `fetch` suelto (`frontend-stack.md`).
- Componentes de `shared/components` (`ui-components.md`); cada archivo de 300 líneas o menos.
- Todo texto visible en los tres catálogos; `schema.d.ts` se regenera con `gen:api`, nunca a mano.
- La UI se verifica con `app-check`; Computer Use está prohibido.

## Matriz de verificación

| AC | Fase | Ciclo | Test | Verificación real |
| :--- | :--- | :--- | :--- | :--- |
| AC-1 | F1 | C1 | `server/tests/unit/src/content_studio/motion/test_bundle_cache.py::test_ac1_cache_key_and_reuse` | segundo cuadro fijo más rápido que el primero |
| AC-2 | F1 | C2 | `server/tests/unit/src/content_studio/services/test_motion_still.py::test_ac2_still_job` | PNG en `out/motion/` |
| AC-3 | F1 | C3 | `server/tests/unit/src/content_studio/api/test_motion_routes.py::test_ac3_compositions_route` | `GET /motion/compositions` |
| AC-4 | F2 | C4 | `client/tests/unit/src/features/motion/schemaFields.test.ts` | solo vitest |
| AC-5 | F2 | C5 | `client/tests/unit/src/features/motion/MotionPage.test.tsx` | `app-check` |
| AC-6 | F2 | C6 | `client/tests/unit/src/features/engines/EngineCard.test.tsx` | `app-check` |
| AC-7 | F3 | - | `tests/e2e/motion/happy-preview-render.e2e.ts`, `tests/e2e/motion/neg-engine-missing.e2e.ts` | `test-runner --type=e2e` |
| AC-8 | F3 | - | `tests/e2e/app-check/051-motion.check.ts` | `python -m devtools app-check run --scenario=051-motion` |

## WARNING y PENDING

- WARNING: `051-motion-ui.md` (decisiones del formulario y de la vista previa tomadas al ejecutar).
- PENDING: ninguna prevista.
