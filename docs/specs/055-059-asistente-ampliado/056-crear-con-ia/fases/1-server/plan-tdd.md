# Spec 056, fase 1: server

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `NN-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-NN/` o `tmp/spec-NN/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: las tres tareas y su CLI. **AC**: AC-1, AC-2, AC-3. **Depende de**: 055.

## Ciclos TDD

#### Ciclo C1: `script_draft` [AC-1]

- **RED**: `test_script_draft.py::test_ac1_guion_sin_cifras_y_con_duracion`, `test_ac1_check_rechaza_cifras_y_duracion`.
- **GREEN**: `llm/tasks/script_draft.py` y `llm/prompts/script_draft.md`; `TASKS`, `GROUPS` y `studio llm script-draft`.

#### Ciclo C2: `motion_props` [AC-2]

- **RED**: `test_motion_props.py::test_ac2_solo_props_de_texto`, `test_ac2_valida_contra_el_esquema`.
- **GREEN**: `llm/tasks/motion_props.py` (`prepare` lee la composición con `motion.catalog.find`; `text_schema(props)` arma el schema) y su prompt.

#### Ciclo C3: `library_tags` [AC-3]

- **RED**: `test_library_tags.py::test_ac3_reusa_grafia_y_limita`, `test_ac3_prepare_lee_transcripcion`.
- **GREEN**: `llm/tasks/library_tags.py` (`prepare`, `run`, `item_context(conn, item_id)` reutilizable por el chat) y su prompt.

## Matriz e2e

No aplica (fase 2).
