# Spec 048, fase 5: reglas de agentes y fichas de proceso

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `048-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-048/` o `tmp/spec-048/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: los agentes saben cómo escribir motion en este repo: regla `motion.md`, skill oficial fijada, fila en `AGENTS.md` y ficha de `01-done`. **AC**: AC-10. **Depende de**: fases 2 y 4.

## Ciclos TDD

Ordenados por dependencia. La numeración de ciclos es global a la spec; todo AC queda cubierto por al menos un ciclo.

Sin ciclos de código: AC-10 lo prueban `tests/validators/test_structure.py::test_rules_and_skills_synced`, `python -m devtools rules` y `python -m devtools agent-context` (lo corre el `pre-commit` si hay instrucciones staged). La validación headless de `agent-config-testing.md` va en la verificación final.

Contenido de `.agents/rules/motion.md` (menos de 80 líneas; `trigger: model_decision` en su frontmatter de `.claude/` para que no cargue siempre):

- Dónde vive cada cosa (`server/motion/`, `content_studio/motion/`, el motor) y cómo se renderiza (`uv run studio motion render`).
- Tres capas de un tema: tokens medidos con su comentario, componentes que solo leen tokens y reciben `at` en cuadros locales, y reglas del tema.
- Prohibido: `Math.random` (usar `random(seed)`), animaciones o transiciones CSS, `setTimeout`, colores sueltos fuera de `tokens.ts`, sonidos fuera del mapa del tema, datos personales o logos.
- La tabla de errores típicos del agente de la guía (`docs/research/remotion-video/01-fundamentos.md`).
- La revisión: borrador, hoja de contacto con `image-reader` (la ventana principal no abre imágenes), cuadros fijos y render final.

## Matriz e2e

No aplica.
