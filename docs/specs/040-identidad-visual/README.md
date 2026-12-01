# 040: identidad visual «Señal»

| Campo | Valor |
| :--- | :--- |
| Tipo | feature |
| Escala | Large (60+ archivos de `client/`, casi todos con cambios de clase mecánicos) |
| Rama | `feature/040-identidad-visual` |
| Depende de | Nada |
| Investigación | [docs/research/identidad-visual/](../../research/identidad-visual/README.md) |

## Contexto

La UI heredó de klinikae (spec 008) la paleta por defecto de shadcn (zinc + violeta), Geist, radios grandes, sombras en cada tarjeta y controles de 44 px en negrita de 16 px. El usuario pidió investigar cómo se le da identidad propia con este stack y migrar toda la UI a ella. Decisiones D-1 a D-14 en [07-identidad-senal.md](../../research/identidad-visual/07-identidad-senal.md); las tomadas sin preguntar que bloquean, en [`docs/process/WARNING/040-densidad-36px.md`](../../process/WARNING/040-densidad-36px.md).

## Fuera de alcance

Regresión visual con capturas de referencia, Mica, repintar las ondas al cambiar de tema en vivo y quitar la dependencia `geist` ([`PENDING/`](../../process/PENDING/README.md), fichas `040-*`). Los colores del contenido del usuario no cambian (D-12).

## AC

* **AC-1** WHEN se leen los tokens de `:root` y `.dark` THEN cada par de texto llega a 4,5:1 y los bordes de campo y el foco a 3:1 (`tokens.test.ts`).
* **AC-2** WHEN se recorre `client/src/**/*.tsx` THEN no hay hex, `oklch()`/`rgb()` literal ni clase de la paleta de Tailwind fuera de las excepciones razonadas (`raw-colors.test.ts`).
* **AC-3** WHEN se abre cualquier sección en claro u oscuro THEN se ve la marca `UIBrand`, la sección activa con la barra y el ícono en el acento, los grupos en mono y ningún violeta (capturas en `tmp/capturas/despues/`).
* **AC-4** WHEN wavesurfer dibuja una onda THEN sus colores salen de `--wave*` con `waveColors()` (`waveColors.test.ts`).

## Fases

| Fase | Qué | Estado |
| :--- | :--- | :--- |
| 1 | Tokens, fuentes, escala (`tokens.css`, `index.css`, `utilities.css`, `public/fonts/`) y pruebas AC-1 y AC-2 | IMP |
| 2 | Átomos, moléculas y organismos: densidad, peso, radio, interruptor, `UIBrand` y shell | IMP |
| 3 | Pantallas: `waveColors()` y `bg-stage` | IMP |
| 4 | Verificación: capturas con la API simulada, `test-runner --type=all` y e2e con el tope de 8 GB (spec 041) | IMP |

## Commit

`feat: identidad visual «Señal» (grafito cálido, latón y ámbar, Instrument Sans) en toda la UI` en un solo commit, más `docs: investigación de identidad visual con React, Tailwind 4 y shadcn`. Cierre: `git rm -r` de esta carpeta y su fila del índice.
