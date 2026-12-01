# Forma, densidad, elevación, foco y movimiento

## Windows 11 y Fluent 2 (la app corre en Windows 11)

| Tema | Dato | Fuente |
| :--- | :--- | :--- |
| Radio | Controles 4 px; ventanas, diálogos y flyouts 8 px (`ControlCornerRadius`, `OverlayCornerRadius`) | [Geometry](https://learn.microsoft.com/en-us/windows/apps/design/signature-experiences/geometry) (2026-02-19) |
| Elevación | Capas con sombra y contorno de 1 px; profundidad: tooltip 16, flyout 32, diálogo 128 | [Layering](https://learn.microsoft.com/en-us/windows/apps/design/signature-experiences/layering) (2026-02-19) |
| Movimiento | 83, 167 y 250 ms; entrada `cubic-bezier(0, 0, 0, 1)`, salida `cubic-bezier(1, 0, 1, 1)` | [Timing and easing](https://learn.microsoft.com/en-us/windows/apps/design/motion/timing-and-easing) (2026-06-27) |
| Espaciado | Base de 4 px | [Fluent 2 Layout](https://fluent2.microsoft.design/layout) |
| Materiales | Mica como capa base de la ventana | [Mica](https://learn.microsoft.com/en-us/windows/apps/design/style/mica) (2026-07-17); cómo activarlo desde Tauri: no verificado |

Las alturas de control de Fluent 2 (24/32/40 px) y los tokens de Material 3 no se pudieron leer en la fuente primaria: no se usan.

## Tamaño de objetivo

* **WCAG 2.5.8 (AA)**: al menos 24×24 px CSS, o espacio alrededor equivalente ([W3C](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum), 2026-11-02).
* 44×44 px es el criterio 2.5.5 (AAA) y la guía táctil de iOS: en escritorio con mouse da una UI de celular.
* Decisión: **36 px** (`min-h-9`) en botones, campos y filas; 24 px en el interruptor. Supera AA con margen.

## Elevación en oscuro

* La sombra apenas se ve sobre un fondo oscuro: la profundidad la da la **luminosidad** (fondo L 0,165 < tarjeta 0,20 < popover 0,235) y un contorno de 1 px (Radix, Material 2, Windows).
* En claro, la tarjeta se separa con un borde fino y una sombra de 1 px; solo lo que flota (diálogos, menús) lleva sombra amplia.

## Foco

* WCAG 2.4.7 (AA) pide foco visible; 2.4.13 (AAA) pide un perímetro de 2 px con 3:1 frente al estado sin foco ([W3C](https://www.w3.org/WAI/WCAG22/Understanding/focus-appearance)).
* La utilidad `ui-focus` (contorno de 2 px, separación de 2 px) usa `--ring`, que es el acento: 4,7:1 en claro y 10:1 en oscuro sobre el fondo.

## Movimiento

* Lo que ya tiene el repo coincide con Windows: 150–240 ms y la curva `cubic-bezier(0.2, 0, 0, 1)` (`ui-press`, `animate-ui-*`), con `prefers-reduced-motion` respetado en cada utilidad ([MDN](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@media/prefers-reduced-motion)). No se cambia: el movimiento no es donde falta identidad.

## Textura

* Grano o ruido de fondo: descartado. Cuesta GPU en el WebView y compite con la forma de onda; ningún referente de audio profesional lo usa en el chrome (ver 05).
