# 048: decisiones del motor remotion y del proyecto de motion

- **Contexto**: la spec 048 dejó al ejecutor la versión de Node, el commit de la skill oficial y las decisiones técnicas que surgieran al implementar.
- **Elegida**:
  - Node **v24.23.0** (LTS Krypton, 2026-11-30), `node-v24.23.0-win-x64.zip` con sha256 `7f8cb5585b380e593928948c25f94dedea987f5f5a8d51fbbf3b2a1511cc8772` de su `SHASUMS256.txt`.
  - `studio engines` sale de `cli/main.py` a `cli/engines.py` (con sus tests en `cli/test_engines.py`): con `--accept-license` el archivo pasaba de 300 líneas.
  - `installer.needs_acceptance(engine)`: una receta con `accept_license` exige el setting aunque el motor sea comercial; el CLI sale con 2 y `engine_license_required` antes de encolar.
  - Versiones del proyecto: Remotion 4.0.548 en todos los `@remotion/*`, React 19.3.1, zod 4.6.7 (la que trae `@remotion/studio` 4.0.548, con `z.toJSONSchema`) y TypeScript 5.9.3 (no la 7, que cambia el compilador).
  - `catalog.mjs` empaqueta `src/catalog.ts` con el esbuild del motor (`nodePaths`) para leer los esquemas zod sin `node_modules` en el checkout; `render.mjs` carga Remotion con `createRequire` desde los `node_modules` del motor.
  - `motion/engine.py` entró en la fase 2 (lo necesitaba `test_motion.py`), no en la 4.
  - El tipo de cheque de `tsc` (`-m local`) usa un `tsconfig` temporal con `paths` hacia el motor; `@remotion/google-fonts/*` se mapea a `dist/cjs/*`.
  - `test_venvs.py` no suma `remotion` a `LIBRARIES`: esa prueba recorre el registro de narración y música; Node y el render los prueba `test_motion.py`.
  - Las claves `label.engine.remotion` y `license.remotion` de 02 §5 quedan para la spec 051 (las usa la UI): la etapa `i18n` rechaza claves sin uso. Un render que falla sale con `process_failed` (sin código propio).
  - La carpeta del trabajo usa la composición como slug (`jobs/worker.py`): `out/motion/<fecha>-<id>-violet-night-catalog/`.
  - cspell revisa `server/motion/**` con `en,es` (comentarios y textos de relleno en español).
  - Skill oficial: `remotion-best-practices` de `remotion-dev/skills` al commit `10b5cd07`, solo los `.md`, como `.agents/skills/remotion/` (detalle en su `SOURCE.md`).
- **Descartadas**: Node del sistema o winget (D-3); dejar `cli/main.py` sobre el límite (la etapa `validators` no admite excepciones).
- **Cómo revertir**: revertir los commits de la spec 048.
- **Cómo comprobarla**: `uv run studio engines install remotion | cat` (exit 2) y `uv run studio engines install remotion --accept-license`.
- **Pendiente**: [PENDING/048-fuentes-sin-red](../PENDING/048-fuentes-sin-red.md).
