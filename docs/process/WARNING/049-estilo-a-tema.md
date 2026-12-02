# 049: cómo mide `studio motion analyze` los cortes, la paleta y el sonido

- **Contexto**: la autoprueba de AC-9 analiza el catálogo de violet-night (spec 048). Sus escenas cambian con un paneo que pasa por la pantalla vacía: `select='gt(scene,T)'` de ffmpeg no lo ve (el puntaje máximo del video es 0,018, ni con 0,1 aparece un corte). El escalado de la paleta mezclaba el texto con el fondo y el acento no llegaba al 0,5 %. La mediana del RMS de un video con silencios digitales es -120 dB.
- **Elegida**:
  - `cuts.gaps`: además de `scene` (umbral 0,3 para cortes secos), un corte es el primer cuadro vacío (ningún píxel con luma > 48 a 108×192) entre dos tramos con contenido. En el catálogo da 150, 299, 449, 600 y 749 (±1 cuadro de 150, 300, 450, 600 y 750). `cuts.merge` une las dos listas.
  - La paleta muestrea con `scale=96:170:flags=neighbor`: píxeles reales, sin mezclas. En el catálogo sale `#0E0E10` (46 %) y `#F2F1F7` (1 %, ΔE 4,3 de `#E6E5EA`); el violeta del acento queda bajo el 0,5 %.
  - El fondo del sonido no baja de -70 dB, y un evento se parte si llega otro ataque (+6 dB entre ventanas de 10 ms): así los tics de escritura sobre un barrido cuentan uno por uno.
- **Descartadas**: bajar el umbral de `scene` (con 0,01 marca decenas de cuadros dentro de cada paneo); cambiar las transiciones del catálogo a cortes secos (el tema pide paneos); el venv de visión con OpenCV (D-1).
- **Cómo revertir**: quitar `gaps` y `merge` de `motion/cuts.py` y el `flags=neighbor` de `motion/palette.py`.
- **Cómo comprobarla**: `uv run studio motion analyze <violet-night-catalog-9x16.mp4>` y leer `cuts.json` y `palette.json`.
