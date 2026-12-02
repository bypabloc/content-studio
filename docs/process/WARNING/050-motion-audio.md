# 050: balance y reglas de la composición narrada de motion

- **Contexto**: la spec 050 dejó al ejecutor el volumen de la música y las reglas de corte de los subtítulos.
- **Elegida**:
  - Música a volumen fijo 0,18 (≈ -15 dB bajo la voz) con fundidos de 1 s, sin ducking (D-4). En la corrida real (narración Qwen 0.6B `yesid`, ACE-Step `lofi-chill`) la mezcla quedó en -14,0 LUFS con pico real -1,9 dBTP tras `media.normalize` (preset `youtube`).
  - Subtítulos de hasta 3 palabras, 28 caracteres o 1,2 s, cortados tras `. , ; : ? !`; cada fragmento sale en su `until` o 3 cuadros antes del siguiente, lo que llegue primero.
  - Solo se normaliza cuando hay narración: el catálogo de solo SFX (spec 048) sigue sin normalizar (~-22 LUFS) para no subir los efectos 8 dB.
  - El último beat se queda hasta el final (sin paneo de salida) y la firma ocupa el último 1,5 s.
  - La validación también rechaza un beat cuyo texto no aparece (`beat_word_not_found`) antes de encolar.
- **Descartadas**: ducking por palabra (más código; se decide con la escucha); normalizar todo render (subiría los SFX del catálogo); `createTikTokStyleCaptions` (D-1).
- **Cómo revertir**: `DEFAULT_MUSIC_VOLUME` en `services/motion_render.py` y las constantes de `motion/track.py`.
- **Cómo comprobarla**: escuchar `out/motion/spec-050/violet-night-narrated-9x16.mp4` del checkout principal: la voz debe quedar clara sobre la música.
