# Spec 049, fase 3: skill estilo-a-tema

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `049-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-049/` o `tmp/spec-049/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: la skill guía al agente de la referencia al tema verificado. **AC**: AC-8. **Depende de**: fase 2.

## Ciclos TDD

Ordenados por dependencia. La numeración de ciclos es global a la spec; todo AC queda cubierto por al menos un ciclo.

Sin ciclos de código: AC-8 lo prueban `tests/validators/test_structure.py::test_rules_and_skills_synced`, `python -m devtools rules` y `agent-context`. El contenido es el de 02 §4.6; la descripción del frontmatter nombra los disparadores en español («imitar estilo», «tema como este video», «copiar el look»).

## Matriz e2e

No aplica.
