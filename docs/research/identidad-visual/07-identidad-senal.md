# La identidad «Señal» de Content Studio

## Concepto

Un **estudio a media luz**. Atributos: *preciso, cálido, sereno, técnico*. La metáfora es la mesa de mezcla: superficies de **grafito cálido**, una **luz piloto** de latón y ámbar que marca lo activo, la **serigrafía** de los controles en letras mono mayúsculas, y el **rojo de grabación** reservado para grabar y borrar.

## Decisiones

| D | Decisión | Alternativa descartada | Por qué |
| :--- | :--- | :--- | :--- |
| D-1 | Neutros de grafito cálido (matiz 60–80, croma 0,003–0,012) | Zinc frío (285°) de shadcn | El frío con violeta es el «look por defecto»; Linear también pasó a cálido |
| D-2 | Tokens solo en CSS (`tokens.css`), con los nombres de shadcn | DTCG + Style Dictionary; registry propio | Un solo consumidor; los componentes copiados no cambian |
| D-3 | Acento **latón** `oklch(0.55 0.135 62)` con texto blanco en claro, **ámbar** `oklch(0.8 0.145 75)` con texto tinta en oscuro | Un único ámbar en ambos temas | El ámbar sobre blanco da 2:1; el latón da 4,7:1 como texto y 4,9:1 bajo texto blanco |
| D-4 | Error en rojo 25–27°, éxito en verde 155°, a la misma luminosidad | Mantener el rojo de shadcn | El acento (62–75°) queda lejos del error |
| D-5 | Instrument Sans (cuerpo; títulos al 92 % de ancho) y JetBrains Mono (overline, números) | Geist; Hanken Grotesk; Bricolage Grotesque | Geist es el default; Hanken sin `tnum`; Bricolage pesa 200 KB (medición en 03) |
| D-6 | Escala de escritorio: cuerpo 14/20, caption 13, subtítulo 18, título 22, display 32; sin `clamp()` | La escala de 16 px con títulos fluidos | Windows 11: cuerpo 14/20; la ventana no cambia de dispositivo |
| D-7 | Controles de 36 px (`min-h-9`), interruptor de 24×44 | 44 px en todo | WCAG 2.5.8 AA pide 24 px; 44 px es AAA y táctil. Confirmada por el usuario el 2026-12-01 |
| D-8 | `--radius: 0.3rem`: controles ≈ 5–7 px, superficies ≈ 9 px; etiquetas rectangulares (`rounded-sm`) | 0,625 rem con `rounded-2xl` y pastillas | Windows 11: 4 y 8 px |
| D-9 | Elevación por luminosidad en oscuro y borde fino en claro; sombra amplia solo en lo que flota | `shadow-ui` suave en cada tarjeta | Referentes (04) |
| D-10 | Firma: marca con un medidor de cinco barras, sección activa con barra de 2 px e ícono en el acento, grupos de la barra en mono mayúscula | Solo color | Que se reconozca en una captura |
| D-11 | Tokens de dominio: `--wave`, `--wave-progress`, `--wave-region` (wavesurfer los lee con `waveColors()`) y `--stage` (fondo del video en negro puro, igual al exportado) | Valores oklch escritos en cuatro componentes | Las ondas tenían el violeta copiado a mano |
| D-12 | Los colores de contenido del usuario (hablantes, marcadores, subtítulos) no cambian | Pasarlos a tokens | Son datos del documento, no chrome |
| D-13 | Bordes de campo (`--input`) a 3:1 | Borde de 1,3:1 | WCAG 1.4.11; `UIField` lo prometía y no lo cumplía |
| D-14 | Sin textura, sin Mica, sin página de estilo en la app | Grano, Mica de Windows, catálogo vivo | Costo sin AC; Mica desde Tauri sin verificar (ficha en `docs/process/PENDING/`) |

## Tokens

Los valores están en `client/src/styles/tokens.css` y sus contrastes medidos en [02-color.md](02-color.md). Resumen:

| Token | Claro | Oscuro |
| :--- | :--- | :--- |
| `--background` | `oklch(0.975 0.005 80)` papel | `oklch(0.165 0.006 65)` grafito |
| `--card` | `oklch(0.993 0.003 80)` | `oklch(0.2 0.007 65)` |
| `--foreground` | `oklch(0.205 0.012 60)` tinta | `oklch(0.95 0.008 80)` |
| `--primary` | `oklch(0.55 0.135 62)` latón | `oklch(0.8 0.145 75)` ámbar |
| `--accent` | `oklch(0.94 0.04 78)` tinte ámbar | `oklch(0.29 0.035 65)` |
| `--destructive` | `oklch(0.54 0.2 27)` rojo REC | `oklch(0.7 0.18 25)` |
| `--radius` | `0.3rem` | — |
| `--font-sans` / `--font-mono` | Instrument Sans / JetBrains Mono | — |

## Cómo se migró la UI

1. **Tokens y fuentes** (`tokens.css`, `index.css`, `utilities.css`, `public/fonts/`): paleta, radio, sombras, escala tipográfica y las dos fuentes OFL con su licencia.
2. **Átomos, moléculas y organismos** (`shared/components/`, sin tocar `shadcn/`): alto 44 → 36 px, `font-bold` → `font-semibold`, texto de campos 16 → 14 px, tarjetas con radio contenido, etiquetas rectangulares, interruptor de 24×44.
3. **Shell**: marca `UIBrand`, indicador de sección activa y grupos en mono.
4. **Pantallas**: ondas con `waveColors()`, video sobre `bg-stage`.
5. **Verificación**: capturas de las 15 secciones en claro y oscuro con la API simulada de los e2e sobre el build (`vite preview`), revisadas una por una, y la batería completa (`test-runner --type=all`, e2e) con el tope de RAM de 8 GB (spec 041).
