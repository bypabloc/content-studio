# Tipografía

## Por qué cambiar la fuente

Inter es la señal más citada del «look por defecto» de las UI generadas, y Geist es la fuente por defecto de shadcn y de Vercel ([Kosta Canatselis](https://world.hey.com/kostac/spot-the-slop-a-ui-designer-s-guide-to-fixing-ai-defaults-4c448c9c); [ban list](https://github.com/Laith0003/ux-skill/wiki/Anti-AI-slop-ban-list); fechas no verificadas). No es una regla: Linear usa Inter y tiene identidad, porque lo que la da es la disciplina de tokens (ver 05). Pero la fuente es la palanca más barata después del color.

## Medición del 2026-12-01

Archivos variables de `github.com/google/fonts` (`ofl/<familia>/`, todos SIL OFL 1.1), medidos con fontTools: ejes, `tnum` (cifras tabulares), `zero` (cero con barra), conjuntos estilísticos, cobertura de `ñ á é í ó ú ü ¿ ¡ ã õ ç â ê ô à « » – — … €` y peso en woff2 (completo y recortado a latín extendido).

| Familia | Ejes | tnum | zero | ss/cv | es/pt | woff2 KB | latín KB |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| BricolageGrotesque | opsz 12–96, wght 200–800, wdth 75–100 | sí | no | — | completo | 200 | 159 |
| Figtree | wght 300–900 | sí | no | ss01 ss02 | completo | 27.2 | 22.2 |
| HankenGrotesk | wght 100–900 | no | no | ss01 ss02 ss03 | completo | 56 | 37.6 |
| InstrumentSans | wdth 75–100, wght 400–700 | sí | no | ss01 ss02 ss03 ss04 ss05 ss06 ss07 ss08 ss09 ss10 ss11 ss12 | completo | 86.6 | 78.4 |
| JetBrainsMono | wght 100–800 | no | sí | — | completo | 70 | 41.9 |
| Manrope | wght 200–800 | sí | no | — | completo | 52.6 | 28 |
| MartianMono | wght 100–800, wdth 75–112.5 | no | no | cv01 cv02 | completo | 61.9 | 42.8 |
| Onest | wght 100–900 | sí | no | ss01 ss02 | completo | 81.9 | 40 |
| SchibstedGrotesk | wght 400–900 | sí | sí | — | completo | 68.8 | 52.3 |
| SpaceGrotesk | wght 300–700 | sí | sí | ss01 ss02 ss03 ss04 ss05 | completo | 48.1 | 29.2 |

Lectura:

* **Hanken Grotesk no trae `tnum`**: los tiempos y los LUFS saltarían al cambiar. Descartada para UI con números vivos.
* **Instrument Sans** es la única sans con eje de **ancho** (75–100) además de peso, `tnum` y doce conjuntos estilísticos: un mismo archivo da cuerpo normal y títulos compactos.
* **Bricolage Grotesque** pesa 200 KB y tiene un carácter fuerte: para una marca de marketing, no para una UI densa.
* Las **mono** son tabulares por construcción (no necesitan `tnum`). JetBrains Mono trae `zero` y 1179 glifos; Martian Mono es ancha (eje wdth hasta 112,5) y ocupa más en un timecode.
* Recortar a latín ahorra poco en Instrument Sans (87 → 78 KB): no compensa perder idiomas. Las fuentes van completas.

## Autoalojar en Tauri

* La CSP de `client/src-tauri/tauri.conf.json` ya tiene `font-src 'self' data:`: un woff2 en `client/public/fonts/` carga sin red ni CDN. La [doc de CSP de Tauri](https://v2.tauri.app/security/csp/) (2025-04-07) muestra el ejemplo con Google Fonts; para fuentes locales basta `'self'`.
* `@font-face` con `font-weight: 400 700` y `font-stretch: 75% 100%` declara los rangos del archivo variable; `font-display: swap` evita texto invisible.
* `preload` no hace falta: el archivo es local y lo sirve el propio WebView.
* La licencia OFL exige distribuir el aviso: `InstrumentSans-OFL.txt` y `JetBrainsMono-OFL.txt` van junto a cada archivo.

## Escala

* Windows 11 (Segoe UI Variable): caption 12/16, cuerpo 14/20, cuerpo grande 18/24, subtítulo 20/28, título 28/36, en píxeles efectivos y sin ajustar por pantalla ([Typography in Windows](https://learn.microsoft.com/en-us/windows/apps/design/signature-experiences/typography), actualizada 2026-07-14).
* **Sin `clamp()`**: la ventana de escritorio no cambia de dispositivo; un título fluido solo crece con el ancho de la ventana. Inferencia de la guía de Windows (no es regla explícita).
* En rem (no px) para respetar el tamaño de fuente del sistema.
* Números que cambian: `font-variant-numeric: tabular-nums` ([Tailwind](https://tailwindcss.com/docs/font-variant-numeric)) o la mono.

## Íconos

* lucide traza a 2 px y por defecto el trazo escala con `size` ([lucide.dev](https://lucide.dev/guide/react/basics/stroke-width)). `lucide-react` 1.80.0 instalado tiene `absoluteStrokeWidth` (medido en sus tipos).
* Un trazo de 1,5 aligera y cambia el carácter. Aquí se mantiene 2 px: con cuerpo de 14 px, 1,5 se pierde en el tema oscuro (decisión de 07).
