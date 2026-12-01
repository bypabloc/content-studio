# Color: OKLCH, escalas, neutros, acento y contraste

## OKLCH

* Luminosidad perceptual uniforme: sumar la misma L a dos matices los aclara igual; por eso se puede derivar el oscuro ajustando L y croma ([Evil Martians, 2025-05-28](https://evilmartians.com/chronicles/exploring-the-oklch-ecosystem-and-its-tools)).
* Herramientas: oklch.com (selector), Harmonizer (paletas con contraste APCA constante), apcach (librería), Polychrom (Figma) (misma fuente). Leonardo y Huetone: no evaluados.

## Escalas de 12 pasos (Radix)

| Paso | Rol |
| :--- | :--- |
| 1–2 | Fondo de la app y fondo sutil |
| 3–5 | Fondo de elemento: normal, hover, activo |
| 6–8 | Bordes y anillo de foco |
| 9–10 | Sólido (máximo croma) y su hover |
| 11–12 | Texto de bajo y alto contraste |

Fuente: [Radix, Understanding the scale](https://www.radix-ui.com/colors/docs/palette-composition/understanding-the-scale). Los pasos 11 y 12 garantizan APCA Lc 60 y 90 sobre el paso 2 (garantía APCA, no WCAG). Los tokens de shadcn se mapean a estos roles: `background` 1, `muted` 3, `border` 6, `input` 7–8, `primary` 9, `primary-hover` 10, `muted-foreground` 11, `foreground` 12.

## Neutros teñidos

* Grises con croma 0,004–0,012 hacia un matiz dan «clima» sin color visible. Linear (marzo de 2026) pasó de un gris azulado a uno cálido y advierte que demasiado cálido se ve «sucio»: lo ajustó por token ([Linear](https://linear.app/now/behind-the-latest-design-refresh)).
* Un tinte en la **vista previa de video** altera la percepción del color del medio (pedido de Kdenlive de 2025; DaVinci usa gris neutro; no verificado en fuente oficial): el escenario del video va sin croma.

## Acento y estados

* Un solo acento, reservado para la acción principal, la selección, el foco y lo activo (Figma UI3, Linear; ver 05).
* El acento no comparte matiz con el error: un naranja de marca y un rojo de error se confunden. Con el error en ~25° (rojo), el acento va a ~62–75° (latón, ámbar).
* Estados con la misma L y croma parejo para que se lean como familia: éxito ~155°, error ~25° (propuesta propia).

## Modo oscuro

* No invertir: diseñar el oscuro a mano, con fondo gris teñido (L ≈ 0,15–0,18, no negro), elevación por **luminosidad** (fondo < tarjeta < popover) y menos croma en el acento ([Radix](https://www.radix-ui.com/colors/docs/palette-composition/understanding-the-scale); [master.dev, 2024-11-25](https://blog.master.dev/tweaking-one-set-of-colors-for-light-dark-modes)).
* `color-scheme: dark` en `.dark` hace que las barras de desplazamiento y los controles nativos sigan al tema.

## Contraste

* **WCAG 2.2** es el requisito: 4,5:1 para texto, 3:1 para texto grande y para lo no textual (bordes de campo, foco, íconos; 1.4.11) ([W3C](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)).
* **APCA** sirve de guía, no de norma: salió del borrador de WCAG 3 en julio de 2023 y en abril de 2026 el algoritmo de WCAG 3 sigue sin definir ([Adrian Roselli, 2026-04-13](https://adrianroselli.com/2026/04/wcag3-contrast-as-of-april-2026.html)).
* En este repo la prueba `client/tests/unit/src/styles/tokens.test.ts` convierte oklch a sRGB y calcula el contraste WCAG de cada par (ver 06).

## Medición del 2026-12-01: los tokens de la identidad Señal

Contraste WCAG calculado desde los valores oklch de `tokens.css`.

### Claro

| Par | Contraste | Mínimo |
| :--- | :--- | :--- |
| `foreground` / `background` | 16.69 | 4.5 |
| `foreground` / `card` | 17.58 | 4.5 |
| `foreground` / `muted` | 15.27 | 4.5 |
| `foreground-secondary` / `background` | 7.89 | 4.5 |
| `foreground-secondary` / `card` | 8.32 | 4.5 |
| `muted-foreground` / `background` | 5.6 | 4.5 |
| `muted-foreground` / `card` | 5.9 | 4.5 |
| `muted-foreground` / `muted` | 5.12 | 4.5 |
| `primary-foreground` / `primary` | 4.89 | 4.5 |
| `primary-foreground` / `primary-hover` | 6.31 | 4.5 |
| `primary` / `background` | 4.69 | 4.5 |
| `primary` / `card` | 4.94 | 4.5 |
| `accent-foreground` / `accent` | 7.29 | 4.5 |
| `secondary-foreground` / `secondary` | 13.64 | 4.5 |
| `destructive` / `background` | 5.22 | 4.5 |
| `destructive` / `card` | 5.5 | 4.5 |
| `destructive` / `destructive-soft` | 4.76 | 4.5 |
| `card` / `destructive` | 5.5 | 4.5 |
| `success` / `background` | 5.29 | 4.5 |
| `success` / `success-soft` | 4.97 | 4.5 |
| `sidebar-foreground` / `sidebar` | 15.59 | 4.5 |
| `sidebar-accent-foreground` / `sidebar-accent` | 13.93 | 4.5 |
| `input` / `card` | 3.3 | 3 |
| `input` / `background` | 3.13 | 3 |
| `ring` / `background` | 4.69 | 3 |
| `ring` / `card` | 4.94 | 3 |

### Oscuro

| Par | Contraste | Mínimo |
| :--- | :--- | :--- |
| `foreground` / `background` | 16.65 | 4.5 |
| `foreground` / `card` | 15.65 | 4.5 |
| `foreground` / `muted` | 13.84 | 4.5 |
| `foreground-secondary` / `background` | 10.31 | 4.5 |
| `foreground-secondary` / `card` | 9.69 | 4.5 |
| `muted-foreground` / `background` | 7.2 | 4.5 |
| `muted-foreground` / `card` | 6.77 | 4.5 |
| `muted-foreground` / `muted` | 5.99 | 4.5 |
| `primary-foreground` / `primary` | 9.54 | 4.5 |
| `primary-foreground` / `primary-hover` | 11.35 | 4.5 |
| `primary` / `background` | 10.12 | 4.5 |
| `primary` / `card` | 9.51 | 4.5 |
| `accent-foreground` / `accent` | 9.81 | 4.5 |
| `secondary-foreground` / `secondary` | 13.44 | 4.5 |
| `destructive` / `background` | 6.66 | 4.5 |
| `destructive` / `card` | 6.26 | 4.5 |
| `destructive` / `destructive-soft` | 4.85 | 4.5 |
| `card` / `destructive` | 6.26 | 4.5 |
| `success` / `background` | 9.5 | 4.5 |
| `success` / `success-soft` | 6.82 | 4.5 |
| `sidebar-foreground` / `sidebar` | 17.2 | 4.5 |
| `sidebar-accent-foreground` / `sidebar-accent` | 14.24 | 4.5 |
| `input` / `card` | 3.01 | 3 |
| `input` / `background` | 3.21 | 3 |
| `ring` / `background` | 10.12 | 3 |
| `ring` / `card` | 9.51 | 3 |

Antes, el borde de los campos (`--input`, oklch 0,92) daba 1,3:1 sobre blanco, aunque `UIField` decía «contraste ≥ 3:1». Ahora `--input` llega a 3:1 en ambos temas y `--border` queda para separar superficies.
