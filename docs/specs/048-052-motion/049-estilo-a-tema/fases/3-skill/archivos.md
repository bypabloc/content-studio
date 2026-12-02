# Spec 049, fase 3: archivos

Rutas desde la raíz, agrupadas por módulo. Cada archivo con su verificación; cada archivo de fuente queda en 300 líneas o menos (`codigo-python.md`).

## .agents/ y .claude/

### Crear

- `.agents/skills/estilo-a-tema/SKILL.md` y `.claude/skills/estilo-a-tema/SKILL.md` (con `python -m devtools rules --sync`).
  - Verify: `python -m devtools rules` y `python -m devtools agent-context`

### Modificar

- `.agents/rules/motion.md` (y su espejo) — una línea que remite a la skill para temas nuevos.
- `docs/process/01-done/motion.md` — «Qué hace hoy» con el análisis.
