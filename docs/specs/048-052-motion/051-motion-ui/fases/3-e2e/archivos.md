# Spec 051, fase 3: archivos

Rutas desde la raíz, agrupadas por módulo. Cada archivo con su verificación; cada archivo de fuente queda en 300 líneas o menos (`codigo-python.md`).

## tests/e2e/

### Crear

- `tests/e2e/motion/happy-preview-render.e2e.ts`, `tests/e2e/motion/neg-engine-missing.e2e.ts` y sus respuestas grabadas en `tests/e2e/_api/`.
  - Verify: `python -m devtools test-runner --type=e2e`
- `tests/e2e/app-check/051-motion.check.ts` con `test` de `fixture.ts`.
  - Verify: `python -m devtools app-check run --scenario=051-motion`
