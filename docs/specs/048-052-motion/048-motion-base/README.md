# Spec 048: motion base con Remotion y el tema violet-night

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `048-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-048/` o `tmp/spec-048/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

| Campo | Valor |
| :--- | :--- |
| Tipo | feature |
| Escala | Large (11+ archivos) |
| Rama | `feature/048-motion-base` desde `origin/dev`, en `../content-studio-worktrees/048-motion-base/` |
| Depende de | ninguna |
| Origen | Pedido del usuario · [`docs/research/remotion-video/`](../../../research/remotion-video/README.md) |

## Objetivo

Que content-studio renderice videos de motion graphics con Remotion: un motor `remotion` que se instala bajo demanda (Node portable, dependencias fijadas y navegador headless), un proyecto Remotion versionado en `server/motion/` con el tema violet-night y su catálogo, y el trabajo `motion.render` en la cola, con `uv run studio motion render`.

## Cuándo leer cada archivo

| Archivo | Qué trae | Cuándo leer |
| :--- | :--- | :--- |
| [01-contexto-y-decision.md](01-contexto-y-decision.md) | Precondición, términos, hallazgos, decisiones D-n, fuera de alcance, AC, debe sonar | Primero |
| [02-diseno.md](02-diseno.md) | Flujo, CLI, receta, proyecto Remotion, tema, servicio y textos | Antes de la primera fase |
| [fases/1-receta/](fases/1-receta/plan-tdd.md) | Familia `motion`, paso `npm` y aceptación de licencia | Al implementar la fase 1 |
| [fases/2-proyecto-y-tema/](fases/2-proyecto-y-tema/plan-tdd.md) | `server/motion/`, tema violet-night, catálogo y validador de fuentes | Al implementar la fase 2 |
| [fases/3-sfx/](fases/3-sfx/plan-tdd.md) | Efectos de sonido sintetizados con stdlib | Al implementar la fase 3 |
| [fases/4-servicio-y-cli/](fases/4-servicio-y-cli/plan-tdd.md) | `motion.render`, `render_main` y `studio motion render` | Al implementar la fase 4 |
| [fases/5-reglas-de-agentes/](fases/5-reglas-de-agentes/plan-tdd.md) | Regla `motion.md`, skill oficial y fichas de proceso | Al implementar la fase 5 |
| [03-verificacion-final.md](03-verificacion-final.md) | Batería, render real, mediciones, cierre y PR | Con todos los commits hechos |

## Estado por fase

Estados: `PEN` (pendiente) o `IMP` (implementada, con su commit). El estado va en la última columna.

| Fase | Qué | Ciclos | AC | Commit | Estado |
| :--- | :--- | :--- | :--- | :--- | :--- |
| F1 | [Receta y licencia](fases/1-receta/plan-tdd.md) | C1, C2, C3 | AC-1, AC-2, AC-3 | 008f0bfa | IMP |
| F2 | [Proyecto y tema](fases/2-proyecto-y-tema/plan-tdd.md) | C4, C5 | AC-4, AC-5 | e6418697 | IMP |
| F3 | [SFX](fases/3-sfx/plan-tdd.md) | C6 | AC-6 | 0e2fa258 | IMP |
| F4 | [Servicio y CLI](fases/4-servicio-y-cli/plan-tdd.md) | C7, C8 | AC-7, AC-8 | 0ecadf48 | IMP |
| F5 | [Reglas de agentes](fases/5-reglas-de-agentes/plan-tdd.md) | - | AC-10 | b2cc5461 | IMP |
| FV | [Verificación final](03-verificacion-final.md) | - | todos (AC-9 aquí) | 6fbe4020 | IMP |

## Decisiones cerradas (no reabrir)

Una línea por decisión; el motivo y la alternativa descartada van en [01 §3](01-contexto-y-decision.md#3-solución).

1. **D-1**: Remotion entra como motor bajo demanda (`remotion`), con su licencia aceptada antes de instalar; el instalador de la app no lo trae (usuario, 2026-12-01).
2. **D-2**: el primer tema es **violet-night**, una de las 8 familias de la guía (usuario, 2026-12-01).
3. **D-3**: Node portable fijado con su sha256 en la receta (paso `download`), no Node del sistema ni winget.
4. **D-4**: paso de receta nuevo `npm`: copia `package.json` y `package-lock.json` de `server/motion/`, corre `npm ci` y `remotion browser ensure`.
5. **D-5**: el proyecto vive en `server/motion/` (lo empaqueta `devtools bundle` sin cambios); sus `node_modules` viven en la carpeta del motor y el bundler los resuelve con `webpackOverride`.
6. **D-6**: render con un script Node propio (`server/motion/scripts/render.mjs`: `bundle` + `selectComposition` + `renderMedia`) que imprime el avance en JSON por línea.
7. **D-7**: un lienzo de 1080×1920 por tema, escalado a 16:9, 9:16, 4:5 y 1:1 con la prop `format` y `calculateMetadata`.
8. **D-8**: los SFX se sintetizan con stdlib (`wave` + `math`) en la carpeta del motor; el repo no versiona audio.
9. **D-9**: `catalog.json` versionado, generado desde los esquemas zod (`z.toJSONSchema`); Python lo lee sin Node.
10. **D-10**: las reglas de Remotion se hacen cumplir con un validador de `tests/validators/`, no con un hook.
11. **D-11**: la skill oficial de Remotion se copia fijada a un commit en `.agents/skills/remotion/` (y su espejo en `.claude/`).
12. **D-12**: `motion.render` es `RESOURCE = 'cpu'`: no toma el candado de la GPU.

## Reglas críticas

- Solo lo que piden los AC; nada de «Fuera de alcance».
- Cada `.py`, `.ts`, `.tsx` y `.mjs` de fuente en 300 líneas o menos; tests en 800 (`tests/validators/file-size.json` ya cubre `server/motion/`).
- Dos capas: el server solo usa stdlib arriba; Node corre en un subproceso.
- En `server/motion/src/`: animar solo desde `useCurrentFrame()`; nada de `Math.random`, animaciones o transiciones CSS, `setTimeout` ni colores hex fuera de `tokens.ts` (lo exige el validador de AC-4).
- **Ningún dato personal en el tema**: `Signature` no trae un nombre por defecto; sin logos ni fotos reales (`PhotoCard` dibujada).
- Textos visibles en los tres catálogos `messages/{es,en,pt}.json`; identificadores en inglés.
- Versiones exactas en `server/motion/package.json` (sin `^` ni `~`): Remotion 4.0.548 en todos los paquetes `@remotion/*`.

## Matriz de verificación

| AC | Fase | Ciclo | Test | Verificación real |
| :--- | :--- | :--- | :--- | :--- |
| AC-1 | F1 | C1 | `server/tests/unit/src/content_studio/engines/test_recipes.py::test_ac1_motion_family_and_npm_step` | `uv run studio engines list` muestra `remotion` |
| AC-2 | F1 | C2 | `server/tests/unit/src/content_studio/engines/test_steps.py::test_ac2_npm_step_runs_ci_and_browser` | `uv run studio engines install remotion --accept-license` |
| AC-3 | F1 | C3 | `server/tests/unit/src/content_studio/engines/test_installer.py::test_ac3_remotion_requires_license` | instalar sin `--accept-license` sale con `engine_license_required` |
| AC-4 | F2 | C4 | `tests/validators/test_motion_sources.py::test_ac4_forbidden_patterns` | solo pytest |
| AC-5 | F2 | C5 | `server/tests/unit/src/content_studio/motion/test_catalog.py::test_ac5_catalog_shape` · `server/tests/integration/test_motion.py::test_ac5_catalog_in_sync` (`-m local`) | `uv run pytest -m local` |
| AC-6 | F3 | C6 | `server/tests/unit/src/content_studio/motion/test_sfx.py::test_ac6_sfx_files` | pico y duración de cada WAV |
| AC-7 | F4 | C7 | `server/tests/unit/src/content_studio/services/test_motion_render.py::test_ac7_validate_and_command` | caso de error del CLI |
| AC-8 | F4 | C8 | `server/tests/unit/src/content_studio/motion/test_render_main.py::test_ac8_progress_and_result` | `logs/jobs/<id>.log` con avance |
| AC-9 | FV | - | `server/tests/integration/test_motion.py::test_ac9_still` (`-m local`) | render real 9:16 y 4:5, ffprobe y hoja de contacto con `image-reader` |
| AC-10 | F5 | - | `tests/validators/test_structure.py::test_rules_and_skills_synced` | `python -m devtools agent-context` y `rules` |

## WARNING y PENDING

- WARNING: `048-motion-base.md` (versión de Node elegida, commit de la skill oficial y cualquier decisión del ejecutor).
- PENDING: `048-fuentes-sin-red.md` (las fuentes de Google se descargan al renderizar; sin red el render falla).
