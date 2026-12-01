# Arquitectura de tokens en shadcn v4 y Tailwind 4

## Cómo personaliza shadcn

| Mecanismo | Qué es | Evidencia |
| :--- | :--- | :--- |
| Pares semánticos | `background`/`foreground`, `primary`/`primary-foreground`, `card`, `popover`, `muted`, `accent`, `destructive`, `border`, `input`, `ring`, `chart-1…5`, `sidebar-*`, en `:root` y `.dark` | [ui.shadcn.com/docs/theming](https://ui.shadcn.com/docs/theming) |
| `@theme inline` | Expone cada variable como utilidad (`--color-primary: var(--primary)` → `bg-primary`). `inline` guarda la referencia `var()`, por eso el cambio de `.dark` se ve en vivo | [tailwindcss.com/docs/theme](https://tailwindcss.com/docs/theme); en este repo, `client/src/styles/tokens.css` desde la spec 008 |
| Radio derivado | `--radius-md: calc(var(--radius) * 0.8)`: cambiar `--radius` mueve toda la escala | shadcn theming |
| Color propio | `--warning` en `:root`/`.dark` y `--color-warning: var(--warning)` en `@theme inline` | shadcn theming |
| `@custom-variant dark` | El modo oscuro por clase (`.dark` en `<html>`) | shadcn theming; `client/src/index.css` |
| `@utility` | Utilidades propias con variantes (`ui-press`, `ui-typography-*`) | [tailwindcss.com/docs/adding-custom-styles](https://tailwindcss.com/docs/adding-custom-styles) |
| `--color-*: initial` | Quita la paleta por defecto de Tailwind (`bg-violet-500` deja de existir) | Tailwind theme (no aplicado aquí: ver 06) |

## Estilos, presets y registries (CLI v4)

* **Estilos**: el paquete `shadcn` 4.23.0 instalado define seis estilos (`vega`, `nova`, `maia`, `lyra`, `mira`, `luma`) en dos bases (`radix-*`, `base-*`); este repo usa `base-nova` (`client/components.json`). Medido con `rg` sobre `node_modules/shadcn/dist` el 2026-12-01. Cambian espaciado y radios de las clases copiadas, no la paleta.
* **Presets** (marzo de 2026): un código corto que empaqueta colores, íconos, fuentes y radio, aplicado con `shadcn init --preset` y armado en `shadcn create` ([changelog CLI v4](https://ui.shadcn.com/docs/changelog/2026-03-cli-v4)). Sirven para arrancar; un preset compartido sigue siendo compartido.
* **Registries**: tipos `registry:style`, `registry:theme`, `registry:base` y `registry:font` (presentes en el CLI instalado). Sirven para distribuir un tema a varias apps ([registry-item-json](https://ui.shadcn.com/docs/registry/registry-item-json)). Con una sola app es YAGNI.
* **tweakcn** y editores similares: generan el bloque `:root`/`.dark`. Útiles para explorar; no verificados como fuente.

## Capas de tokens

| Capa | Ejemplo | Quién la usa | Referente |
| :--- | :--- | :--- | :--- |
| Primitivos | Rampa de matiz, `oklch(0.55 0.135 62)` | Solo `tokens.css` | Primer: los primitivos «no deben usarse directamente» ([primer.style](https://primer.style/foundations/color/overview)) |
| Semánticos | `--primary`, `--muted-foreground`, `--wave` | Átomos y pantallas, como utilidades | Atlassian: elegir el token por su significado, no porque el color coincida ([atlassian.design](https://atlassian.design/foundations/tokens/design-tokens/)) |
| De componente | `--card-spacing` de `Card` | El componente | shadcn `card.tsx` |

* **DTCG 2025.10** (28 de octubre de 2025): primera versión estable del formato de tokens del Design Tokens Community Group (`$value`, `$type`, alias `{grupo.token}`, tipos `color`, `dimension`, `shadow`, `typography`). Es un informe de Community Group, no un estándar W3C ([anuncio](https://w3.org/community/design-tokens/2025/10/28/design-tokens-specification-reaches-first-stable-version/), [formato](https://www.designtokens.org/tr/2025.10/format/)). Style Dictionary v5 lo adopta como formato base (según zeroheight; no verificado en el repo de Style Dictionary).
* **Para este repo**: CSS como fuente única (opción A). DTCG + Style Dictionary agrega un paso de build para un solo consumidor; queda descartado mientras no haya otro (ver 07, D-2).

## Estilar sin editar `shadcn/`

1. **Tokens** (`:root`, `.dark`, `--radius`, `--font-*`): cambian lo que las clases de shadcn leen.
2. **Átomos que envuelven** (`UIButton` sobre `Button`): pasan `className` con el tono, el alto y el radio propios; `cn` (tailwind-merge) resuelve el conflicto a favor del átomo.
3. **`data-slot`**: cada pieza de shadcn lleva `data-slot="button"`, `"card"`…; un selector `[data-slot=card]` o `in-data-[slot=…]:` la alcanza sin tocar el archivo. Práctica general, no documentada como API de shadcn (no verificado).

## Antipatrones

* Cambiar solo `--primary` y dejar Geist, el radio y las sombras: sigue viéndose «shadcn».
* Hex o `bg-violet-500` en una pantalla: no cambia con el tema ni con la identidad.
* Editar los archivos copiados para algo que cabe en un token o en un átomo: la próxima copia de shadcn lo pisa.
* Un registry o Style Dictionary para una sola app.
