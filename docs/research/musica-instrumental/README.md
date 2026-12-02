# Música instrumental sin voz en 8 GB (diciembre de 2026)

Investigación del 2026-12-01. Parte de la WARNING [heartmula-canta](../../process/WARNING/heartmula-canta.md): HeartMuLa canta con cualquier prompt (voz entre -1,2 y -11 dB respecto de la mezcla; el límite del proyecto es -25 dB). El equipo es una RTX 4060 Laptop de 8 GB.

**Cómo leer este documento**: las licencias, la VRAM y las duraciones vienen de las fichas de cada proyecto. Ninguna cifra de VRAM se midió todavía en este equipo. Las licencias se anotan como dato: el uso es personal.

## 1. Motores candidatos

| Motor | Licencia | VRAM | Duración máxima | Instrumental | Lectura |
| :--- | :--- | :--- | :--- | :--- | :--- |
| ACE-Step 1.5 2B turbo (el actual) | MIT | Nivel de 6 a 8 GB con el LM de 0,6B, INT8 y offload ([GPU_COMPATIBILITY](https://raw.githubusercontent.com/ace-step/ACE-Step-1.5/HEAD/docs/en/GPU_COMPATIBILITY.md)) | 10 s a 10 min | Sin flag; con prompt sin letra, los 126 presets pasaron `--evaluate` | Sigue siendo la base |
| ACE-Step 1.5 XL (4B) | MIT | 12 GB o más con offload | — | — | No cabe |
| DiffRhythm v1.2 base | Apache 2.0 | 8 GB con `--chunked` ([repo](https://github.com/ASLP-lab/DiffRhythm)) | ~95 s | **Sí**: modo instrumental desde el 2025-03-09 | Candidato, pero pide Python 3.10 y espeak-ng (el piso de los motores es 3.11) |
| InspireMusic 1.5B | Apache 2.0 | Sin cifra | 30 s a 48 kHz | Ejemplos instrumentales | Probar solo si se confirma la VRAM |
| SongBloom 2B | Apache 2.0 (PyPI y HF) | Sin cifra | 150 s | Sin confirmar | Pensado para canciones |
| Magenta RealTime 2 | Código Apache 2.0, pesos CC-BY 4.0 | Sin cifra | Streaming | No menciona voz | Otro caso de uso (en vivo) |
| Stable Audio Open Small y 1.0 | Stability Community License | ~12 GB reportados para 1.0 | 11 s y 47 s | No genera voces realistas | Mejor en efectos que en música |
| YuE2, JASCO, MusicGen | CC-BY-NC en los pesos | 24 GB (YuE) | — | — | Descartados por VRAM o por ser de 2023-2024 |

## 2. Garantizar que no haya voz

| Medio | Evidencia | Costo |
| :--- | :--- | :--- |
| Prompt sin letra con tags instrumentales | Solo DiffRhythm tiene un modo instrumental. En HeartMuLa, cinco prompts no bajaron de -11 dB | Nulo; necesario pero no suficiente |
| `htdemucs` (ya en el venv de ACE-Step, `music/evaluation.py`) | SDR de 9,0 dB en voces (MUSDB HQ); `htdemucs_ft` tarda ~4 veces más | Medio; ya medido en este equipo |
| BS-RoFormer | Voces a 10,66 dB, mejor que HT Demucs ([arXiv 2309.02612](https://arxiv.org/abs/2309.02612)) | Mayor; pesos de terceros |
| Detector de canto liviano (PANNs, YAMNet, BEATs) | No se encontró uno abierto y confiable para canto | — |

**Conclusión**: la red de seguridad es la medición real (stem de voz frente a la mezcla), y no hay un detector más barato que demucs. Si la pista canta, se puede regenerar (lo que hace `--retries`) o quedarse con el stem sin voz de demucs como último recurso.

## 3. Loops y sincronía

* `beat_this` (MIT, ISMIR 2024) da los beats y los downbeats, y corre en CPU si no hay CUDA.
* Los presets ya fijan el BPM y el compás: una pista se puede cortar en un compás entero (`4 × 60 / BPM` s en 4/4) con un fundido de 50 a 100 ms, sin detectar beats.
* ACE-Step lista `repaint` y `cover`; no está confirmado qué modelo del 2B los soporta.

## 4. Propuesta para content-studio

| Prioridad | Qué | Dónde | Estado |
| :--- | :--- | :--- | :--- |
| 1 | **Red de seguridad de voz siempre activa**: medir con demucs cada pista de los dos motores; si canta, regenerar (ACE-Step) y, si sigue, entregar el stem sin voz con el aviso `music_vocals_removed` | `music/evaluation.py`, `music_main.py`, receta de HeartMuLa (demucs) | Hecho en la spec 053 |
| 2 | Loop sin corte: cortar en un compás entero con el BPM del preset y un fundido | `music/duration.py` | [02-next](../../process/02-next/README.md) |
| 3 | Probar DiffRhythm en modo instrumental (VRAM, tiempo y voz con demucs) | Receta nueva | [02-next](../../process/02-next/README.md), con la duda del Python 3.10 |

## Fuentes

* [ACE-Step 1.5](https://github.com/ACE-Step/ACE-Step-1.5) (noticias hasta el 2026-04-02) y [arXiv 2602.00744](https://arxiv.org/abs/2602.00744)
* [DiffRhythm](https://github.com/ASLP-lab/DiffRhythm) (v1.2, mayo de 2025)
* [InspireMusic 1.5B](https://huggingface.co/FunAudioLLM/InspireMusic-1.5B) y [SongBloom](https://huggingface.co/CypressYang/SongBloom)
* [Magenta RealTime 2](https://huggingface.co/google/magenta-realtime-2), [Stable Audio Open Small](https://huggingface.co/stabilityai/stable-audio-open-small)
* [YuE](https://github.com/multimodal-art-projection/YuE), [AudioCraft](https://github.com/facebookresearch/audiocraft)
* [demucs](https://github.com/adefossez/demucs) (v4.1.0), [BS-RoFormer](https://arxiv.org/abs/2309.02612), [beat_this](https://github.com/CPJKU/beat_this)
