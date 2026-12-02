# HeartMuLa canta con el prompt instrumental de la app

- **Contexto**: la regla del proyecto es que la música sea siempre instrumental. HeartMuLa genera voz con cualquier prompt probado. Medido el 2026-12-01 con demucs (`htdemucs`, voz relativa a la mezcla; el límite es -25 dB), una pista de 30 s de `lofi-chill` por variante:
  - prompt actual de la app (`[Intro]`, `[Instrumental]` cada 20 s, `[Outro]` y el tag `instrumental`): **-1,2 dB**;
  - sin letra, con `instrumental` como primer tag: **-2,6 dB**;
  - solo `[Instrumental]` cada 10 s y los tags `instrumental,no vocals`: **-11,2 dB**.
  Antes ya había cantado en dos revisiones del modelo. Las pistas quedaron en `../content-studio-worktrees/retained/heartmula-instrumental/`.
- **Elegida**: la opción (c) por ahora. El selector de motor dice «puede cantar» (`label.music.model.heartmula`) y el README de música lo lista en Problemas conocidos. ACE-Step sigue siendo el recomendado y el que se elige por defecto.
- **Descartadas**:
  - (b) seguir probando prompts: cinco intentos y ninguno baja de -11 dB.
  - (a) quitar el motor en este barrido: toca unos 15 archivos (registro, receta, catálogos, client, e2e, fixtures y docs). Además, con un solo motor de música, `codigo-python.md` pide quitar el Factory Method de `music/engines/`. Es trabajo de una spec propia y borra un motor que el usuario tiene instalado.
- **Red de voz (spec 053)**: HeartMuLa ya pasa por demucs como ACE-Step. Si una pista canta, la app entrega su stem sin voz con el aviso «Se oía una voz…». La pista sale instrumental, pero el instrumental de una canción separada por demucs puede sonar con huecos donde estaba la voz: la escucha decide si alcanza. Medido el 2026-12-01 sobre dos pistas que cantaban (`retained/heartmula-instrumental/`): la voz bajó de -1,3 a -34,5 dB y de -2,6 a -52,5 dB, la duración quedó exacta (30 s, 48 kHz, estéreo) y el volumen bajó de -13,4 a -20,5 LUFS (sin la voz queda menos energía; la Mezcla normaliza al final). El espectrograma muestra una línea tenue cerca de 21-22 kHz que viene de remuestrear a 44,1 kHz para demucs y no se oye. Para escucharlas: `out/music/spec-053/` en el checkout principal.
- **El venv de HeartMuLa de este equipo usa Python 3.10**: es una instalación externa del checkout, anterior a la receta (3.13), y el código pide 3.11 o más (`datetime.UTC`). `studio music --model heartmula` falla al arrancar con `ImportError: cannot import name 'UTC'`. Para usarla hay que reinstalar HeartMuLa desde Motores (la instalación de la app usa la receta). El agente le sumó demucs 4.1.0 y sus dependencias fijadas, y `einops` pasó de 0.8.1 a 0.8.2. Una instalación de la app anterior a esta spec sale desactualizada en Motores; repararla le suma demucs.
- **Recomendación**: (a), con su spec. La decisión queda en manos del usuario porque borra un motor instalado.
- **Además**: el `.venv-heartmula` de este equipo es una instalación externa con Python 3.10, y la receta pide 3.13. Desde `dev`, HeartMuLa falla al arrancar con `ImportError: cannot import name 'UTC' from 'datetime'`. Se arregla reinstalando el motor desde Motores, con permiso del usuario porque reemplaza su instalación.
- **Cómo revertir**: quitar « · puede cantar» de las tres claves del catálogo.
- **Cómo comprobarla**: una pista de 30 s con la voz por debajo de -25 dB, o el motor fuera de `music/engines/registry.py`.
