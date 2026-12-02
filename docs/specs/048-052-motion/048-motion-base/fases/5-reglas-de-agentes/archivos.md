# Spec 048, fase 5: archivos

Rutas desde la raíz, agrupadas por módulo. Cada archivo con su verificación; cada archivo de fuente queda en 300 líneas o menos (`codigo-python.md`).

## .agents/ y .claude/

### Crear

- `.agents/rules/motion.md` y `.claude/rules/motion.md` (con `python -m devtools rules --sync`).
  - Verify: `python -m devtools rules`
- `.agents/skills/remotion/` y `.claude/skills/remotion/` — la skill oficial de Remotion copiada a un commit fijo, con su licencia y un `SOURCE.md` con la URL y el commit (D-11).
  - Verify: `python -m devtools agent-context`

### Modificar

- `AGENTS.md` — fila de `studio motion` en la tabla de herramientas y fila de la regla en «Forma de trabajo».
  - Verify: `python -m devtools agent-context`
- `docs/process/01-done/motion.md` (crear) y su fila en `docs/process/01-done/README.md`.
- `docs/process/WARNING/048-motion-base.md` y `docs/process/PENDING/048-fuentes-sin-red.md` con su fila en cada README.
