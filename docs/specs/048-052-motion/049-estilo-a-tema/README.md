# Spec 049: de un video de referencia a un tema de motion

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `049-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-049/` o `tmp/spec-049/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

| Campo | Valor |
| :--- | :--- |
| Tipo | feature |
| Escala | Medium (6–10 archivos) |
| Rama | `feature/049-estilo-a-tema` desde `origin/dev`, en `../content-studio-worktrees/049-estilo-a-tema/` |
| Depende de | `048-motion-base` (comprobada en la Precondición de 01) |
| Origen | Pedido del usuario · [`docs/research/remotion-video/03-imitar-estilos.md`](../../../research/remotion-video/03-imitar-estilos.md) |

## Objetivo

Que imitar un estilo sea medir y no adivinar: `uv run studio motion analyze ref.mp4` deja hojas de contacto, tiras de cuadros, paleta, cortes y mapa de eventos de sonido con una ficha a medio llenar; `motion pick` y `motion compare` dan colores exactos y comparan una réplica con su referencia; la skill `estilo-a-tema` guía al agente de la ficha al tema en código.

## Cuándo leer cada archivo

| Archivo | Qué trae | Cuándo leer |
| :--- | :--- | :--- |
| [01-contexto-y-decision.md](01-contexto-y-decision.md) | Precondición, hallazgos, decisiones, fuera de alcance, AC | Primero |
| [02-diseno.md](02-diseno.md) | Salidas de `analyze`, algoritmos, CLI y skill | Antes de la primera fase |
| [fases/1-medicion/](fases/1-medicion/plan-tdd.md) | Paleta, cortes, eventos de sonido y hojas | Al implementar la fase 1 |
| [fases/2-servicio-y-cli/](fases/2-servicio-y-cli/plan-tdd.md) | `motion.analyze`, `pick` y `compare` | Al implementar la fase 2 |
| [fases/3-skill/](fases/3-skill/plan-tdd.md) | Skill `estilo-a-tema` | Al implementar la fase 3 |
| [03-verificacion-final.md](03-verificacion-final.md) | Batería, autoprueba con el catálogo de 048, cierre | Con todos los commits hechos |

## Estado por fase

| Fase | Qué | Ciclos | AC | Commit | Estado |
| :--- | :--- | :--- | :--- | :--- | :--- |
| F1 | [Medición](fases/1-medicion/plan-tdd.md) | C1, C2, C3, C4 | AC-1, AC-2, AC-3, AC-4 | b20da154 | IMP |
| F2 | [Servicio y CLI](fases/2-servicio-y-cli/plan-tdd.md) | C5, C6, C7 | AC-5, AC-6, AC-7 | 963ef951 | IMP |
| F3 | [Skill](fases/3-skill/plan-tdd.md) | - | AC-8 | 68397ee6 | IMP |
| FV | [Verificación final](03-verificacion-final.md) | - | todos (AC-9 aquí) | 68374cb5 | IMP |

## Decisiones cerradas (no reabrir)

1. **D-1**: todo se mide con ffmpeg y stdlib (k-means propio, `select=scene`, `astats` y `aspectralstats`); ningún venv de motor.
2. **D-2**: `motion.analyze` es un trabajo de CPU con salida en `out/motion/`; `pick` y `compare` son subcomandos instantáneos sin cola.
3. **D-3**: la ficha sale a medio llenar (paleta, escenas y sonido medidos); tipografía, layout y animaciones los completa el agente con la skill.
4. **D-4**: la diferencia de color es ΔE CIE76 en Lab; alcanza para el umbral de 5 de la guía.
5. **D-5**: las imágenes las revisa `image-reader`; la skill lo dice y nunca las abre la ventana principal.
6. **D-6**: un tema nuevo vive en `server/motion/src/themes/<tema>/` con la estructura de violet-night.

## Reglas críticas

- Solo lo que piden los AC; nada de «Fuera de alcance».
- Solo stdlib en el server; ffmpeg por subproceso con argumentos separados.
- Cada `.py` de fuente en 300 líneas o menos; tests en 800.
- La skill dice qué se copia (sistema: color, ritmo, tipografía equivalente libre, curvas) y qué no (logos, marcas, textos, personas, fotos, música, el video mismo).
- Los videos de referencia del usuario son datos del usuario: `analyze` los lee y nunca los mueve ni los modifica.
- Textos visibles en los tres catálogos; ayuda del CLI en inglés.

## Matriz de verificación

| AC | Fase | Ciclo | Test | Verificación real |
| :--- | :--- | :--- | :--- | :--- |
| AC-1 | F1 | C1 | `server/tests/unit/src/content_studio/motion/test_palette.py::test_ac1_kmeans_palette` | paleta del catálogo de 048 |
| AC-2 | F1 | C2 | `server/tests/unit/src/content_studio/motion/test_cuts.py::test_ac2_parse_scene_cuts` | cortes del catálogo de 048 |
| AC-3 | F1 | C3 | `server/tests/unit/src/content_studio/motion/test_audio_events.py::test_ac3_events_and_classes` | eventos del catálogo de 048 |
| AC-4 | F1 | C4 | `server/tests/unit/src/content_studio/motion/test_sheets.py::test_ac4_sheet_and_strip_commands` | hojas revisadas por `image-reader` |
| AC-5 | F2 | C5 | `server/tests/unit/src/content_studio/services/test_motion_analyze.py::test_ac5_analyze_outputs` | `uv run studio motion analyze` |
| AC-6 | F2 | C6 | `server/tests/unit/src/content_studio/motion/test_pick.py::test_ac6_pick_pixels` | `uv run studio motion pick` |
| AC-7 | F2 | C7 | `server/tests/unit/src/content_studio/motion/test_compare.py::test_ac7_compare_folders` | `uv run studio motion compare` |
| AC-8 | F3 | - | `tests/validators/test_structure.py::test_rules_and_skills_synced` | `python -m devtools agent-context` |
| AC-9 | FV | - | solo la corrida real | autoprueba de 03 §2 |

## WARNING y PENDING

- WARNING: `049-estilo-a-tema.md` (umbrales de la detección de cortes y de eventos elegidos al ejecutar).
- PENDING: ninguna prevista.
