# Hacer cumplir la identidad en el código

| Control | Cómo | Estado en este repo |
| :--- | :--- | :--- |
| Contraste de tokens | Prueba que convierte oklch → sRGB y calcula WCAG por par (texto 4,5:1; borde de campo y foco 3:1), en claro y oscuro | `client/tests/unit/src/styles/tokens.test.ts`: ampliada a la matriz de 02 (spec 040) |
| Sin colores sueltos en las pantallas | Prueba que recorre `client/src/**/*.tsx` buscando hex, `oklch()`/`rgb()` literales y clases de la paleta de Tailwind (`bg-violet-500`, `text-zinc-…`) | `client/tests/unit/src/styles/raw-colors.test.ts` (spec 040), con una lista corta y razonada de excepciones |
| Lint de clases | `oxlint-tailwindcss/no-hardcoded-colors`, `eslint-plugin-tailwind-design-tokens`, `better-tailwindcss/no-restricted-classes` | No adoptado: dependencia nueva para lo que cubre la prueba anterior |
| Quitar la paleta de Tailwind | `--color-*: initial` en `@theme` | No adoptado: `bg-black/40` de los fondos de diálogo y `border-white/60` sobre el video la usan a propósito |
| Regresión visual | `expect(page).toHaveScreenshot()` de Playwright (umbral 0,2, animaciones apagadas, `mask`) | Pendiente: las capturas dependen del sistema y del motor; ver `docs/process/PENDING/` |
| Capturas para revisión | Script con la API simulada de `tests/e2e/support/` sobre el build (`vite preview`), en claro y oscuro | Usado en la spec 040 (`tmp/capturas/`) y `app-check smoke` sobre la app real |
| axe | Contraste y nombres accesibles en la app | `tests/e2e/shell/happy-apariencia-axe.e2e.ts` |

## Colores que no son de la identidad

No pasan por tokens y la prueba los exceptúa por archivo, con su motivo:

* **Datos del usuario**: el color de un hablante, de un marcador del editor, de una palabra clave o de un estilo de subtítulo (ASS). Se guardan en el documento del usuario.
* **Valores de un efecto**: el verde del chroma por defecto (`#00ff00`).
* **Sobre el video**: guías de zona segura en blanco translúcido y los fondos de diálogo en negro translúcido, que no cambian con el tema.

## Checklist de una pantalla nueva

- [ ] Ningún hex, `oklch()` ni clase de paleta en el `.tsx`: solo tokens (`bg-card`, `text-muted-foreground`, `bg-stage`, `--wave`).
- [ ] Controles con los átomos (`UIButton`, `UIField`): heredan alto, radio, peso y foco.
- [ ] El acento solo en la acción principal, la selección y lo activo.
- [ ] Números que cambian con `ui-numeric` o `tabular-nums`.
- [ ] Capturas en claro y oscuro revisadas.
