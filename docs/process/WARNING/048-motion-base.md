# 048: decisiones del motor remotion y del proyecto de motion

- **Contexto**: la spec 048 dejó al ejecutor la versión de Node, el commit de la skill oficial y las decisiones técnicas que surgieran al implementar.
- **Elegida**:
  - Node **v24.23.0** (LTS Krypton, 2026-11-30), `node-v24.23.0-win-x64.zip` con sha256 `7f8cb5585b380e593928948c25f94dedea987f5f5a8d51fbbf3b2a1511cc8772` de su `SHASUMS256.txt`.
  - `studio engines` sale de `cli/main.py` a `cli/engines.py` (con sus tests en `cli/test_engines.py`): con `--accept-license` el archivo pasaba de 300 líneas.
  - `installer.needs_acceptance(engine)`: una receta con `accept_license` exige el setting aunque el motor sea comercial; el CLI sale con 2 y `engine_license_required` antes de encolar.
- **Descartadas**: Node del sistema o winget (D-3); dejar `cli/main.py` sobre el límite (la etapa `validators` no admite excepciones).
- **Cómo revertir**: revertir los commits de la spec 048.
- **Cómo comprobarla**: `uv run studio engines install remotion | cat` (exit 2) y `uv run studio engines install remotion --accept-license`.
- **Pendiente**: [PENDING/048-fuentes-sin-red](../PENDING/048-fuentes-sin-red.md).
