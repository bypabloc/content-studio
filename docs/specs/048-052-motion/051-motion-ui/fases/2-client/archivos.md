# Spec 051, fase 2: archivos

Rutas desde la raíz, agrupadas por módulo. Cada archivo con su verificación; cada archivo de fuente queda en 300 líneas o menos (`codigo-python.md`).

## client/

### Crear

- `client/src/features/motion/{MotionPage,PropsForm,MediaInputs,StillPreview}.tsx`, `schemaFields.ts`, `useMotion.ts`.
  - Verify: `bun run --cwd client test` y `bun run --cwd client typecheck`
- `client/tests/unit/src/features/motion/schemaFields.test.ts`, `client/tests/unit/src/features/motion/MotionPage.test.tsx`.

### Modificar

- `client/src/app/nav.ts` y el enrutado de secciones que lee `navItems()`.
- `client/src/features/engines/EngineCard.tsx` y su test.
- `server/src/content_studio/messages/{es,en,pt}.json` — claves de 02 §5.
  - Verify: `python -m devtools test-runner --type=i18n` y `bun run --cwd client lint`

### Solo lectura

- `client/src/features/narration/LicenseDialog.tsx`, `client/src/features/music/MusicPage.tsx` — patrones de diálogo y de página con cola.
