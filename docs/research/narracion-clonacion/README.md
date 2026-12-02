# Narración: clonación, tomas y voces desde audio libre (diciembre de 2026)

Investigación del 2026-12-01 sobre cómo mejorar la narración en español neutro con voz clonada. Incluye cómo clonar una voz **sin que la persona lea un guion**. Las licencias son un dato: el uso es personal.

## 1. Motores TTS con clonación (estado a diciembre de 2026)

| Motor | Licencia | VRAM | Español | Clonación | Lectura |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Qwen3-TTS 0.6B y 1.7B Base (ya instalados) | Apache 2.0 | 5,2 GB (receta) | Sí | Zero-shot; con `ref_text` clona mejor | El más rápido de acelerar (ver [rendimiento-8gb](../rendimiento-8gb/README.md)) |
| VoxCPM2 (ya instalado) | Apache 2.0 | ~8 GB ([card](https://huggingface.co/openbmb/VoxCPM2)) | Sí (30 idiomas) | Máxima fidelidad con audio y transcripción | Al límite de la VRAM |
| IndexTTS-2.5 | bilibili Model Use License | ~6 GB | Sí (zh, en, ja, es, ar) | Zero-shot con vector de emoción | Actualizar la receta actual (IndexTTS 2) si se usa |
| Chatterbox Multilingual (ya instalado) | MIT | Turbo ~2,3 GB | Sí (23 idiomas) | Zero-shot | Marca de agua PerTh en cada salida |
| CosyVoice 3 (ya instalado) | Apache 2.0 | Sin cifra | Sí | ~3 s con CAM++ | La 3.5 es solo API |
| Fish Audio S2 Pro | No comercial sin acuerdo | Sin cifra | Sí | Con referencia y transcripción | Candidato a probar |
| F5-Spanish | CC-BY-NC | Bajo | Ajustado al español | Pide transcripción | Referencia técnica |
| Spark-TTS, VibeVoice, Higgs Audio v2 | — | Higgs pide 24 GB o más | Spark sin español | VibeVoice no abrió la clonación | Descartados |

Kokoro, Orpheus, Dia, Zonos, Llasa y MegaTTS3 no tienen fuentes verificadas en esta ronda.

## 2. Elegir la mejor toma sin escucharla

| Métrica | Qué mide | Evidencia |
| :--- | :--- | :--- |
| WavLM-SV (`microsoft/wavlm-base-plus-sv`, ~95M) | Parecido con la voz de referencia (coseno) | Métrica de ClonEval ([arXiv 2504.20581](https://arxiv.org/abs/2504.20581)) |
| ECAPA-TDNN (SpeechBrain) | Parecido | Último entre los encoders de TTSDS2 ([arXiv 2506.19441](https://arxiv.org/abs/2506.19441)) |
| DNSMOS (OVRL) | Calidad sin referencia | Correlación moderada (0,41 a 0,57) y estable entre corridas ([arXiv 2603.10904](https://arxiv.org/abs/2603.10904)) |
| UTMOS y UTMOSv2 | Calidad | Cae fuera de dominio o varía entre corridas |
| NISQA | Calidad | Sin correlación en TTSDS2 |

**Combinación**: el WER de whisper (ya existe), WavLM-SV como filtro de parecido y DNSMOS como desempate. Ninguna métrica basta sola, así que el umbral se calibra con las tomas que el usuario ya marcó con ★.

## 3. Limpiar la referencia

No hay un estudio de 2025-2026 que mida si DeepFilterNet3, Resemble Enhance o VoiceFixer mejoran el parecido del clon. Tampoco se confirmó que un denoise agresivo dañe el timbre. Decisión: un A/B medido (misma toma, cruda y limpia, comparada con WavLM-SV y la escucha) antes de agregarlo a la app.

## 4. Pronunciación

No se encontró qué motores aceptan fonemas en español. Lo práctico es un **léxico por usuario** (palabra → cómo se lee) aplicado al texto antes del motor, junto a la normalización que ya hace `narration/text/`.

## 5. Conversión de voz y doblaje

* Seed-VC afirma clonar mejor que RVCv2, sin cifras en español. El TTS ya genera desde texto, así que la conversión de voz no tiene prioridad.
* Para doblar a inglés y portugués: generar en el idioma de destino con la misma referencia (Qwen3-TTS, CosyVoice y Chatterbox son multilingües) y ajustar la duración con `atempo` dentro de un margen. X-Voice y Cross-Lingual F5-TTS siguen en investigación.

## 6. Clonar sin leer un guion

| Enfoque | Estado |
| :--- | :--- |
| Elegir 8 a 12 s limpios de un audio espontáneo (podcast, video) y **transcribirlos con whisper** como `ref_text` | Funciona hoy; es lo que piden Qwen3-TTS, VoxCPM2 y OmniVoice |
| Solo el timbre, sin transcripción (`x_vector_only_mode` de Qwen) | Ya existe como respaldo; clona peor |
| Sin transcripción (RTFree-F5, Confucius4-TTS) | Papers de 2026 sin código verificado |
| Ajuste fino (LoRA) con minutos de audio libre | No investigado en esta ronda |

**Hallazgo en el código**: `profile_takes.choose()` siempre escribe como `<estilo>.txt` el guion del kit (`recording_kit.plain_text`), también para una toma **importada** (`api/routes/voices_import.py`), que dice otra cosa. Los motores que usan `ref_text` reciben un texto que no coincide con el audio. Es un bug, y la base para clonar sin guion: la toma importada se transcribe.

Para elegir el tramo de forma automática: VAD (silencios de ffmpeg o el VAD de faster-whisper), segmentos de whisper de 8 a 12 s sin cortes de palabra, un solo hablante (pyannote si está instalado), y el pico, el ruido y las pausas del chequeo actual (`voice.check`).

## 7. Propuesta para content-studio

| Prioridad | Qué | Estado |
| :--- | :--- | :--- |
| 1 | **Voz desde audio libre**: la toma importada se transcribe con whisper como referencia, y la app sugiere los mejores tramos de 8 a 12 s del archivo | Hecho en la spec 047 |
| 2 | **Léxico de pronunciación** del usuario, aplicado antes del motor | Hecho en la spec 054 |
| 3 | **Puntuación de tomas**: parecido (WavLM-SV) y calidad (DNSMOS) junto al WER en «Comparar» | Spec |
| 4 | A/B de DeepFilterNet3 en la referencia | [02-next](../../process/02-next/README.md) |
| 5 | Doblaje a en/pt con la misma voz | [02-next](../../process/02-next/README.md) |
| 6 | Probar Fish Audio S2 Pro e IndexTTS-2.5 | [02-next](../../process/02-next/README.md) |

## Fuentes

* [Qwen3-TTS 1.7B Base](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-Base) y [arXiv 2601.15621](https://arxiv.org/abs/2601.15621)
* [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2), [IndexTTS-2.5](https://huggingface.co/IndexTeam/IndexTTS-2.5), [Chatterbox Multilingual](https://www.resemble.ai/learn/models/chatterbox-multilingual)
* [CosyVoice 3](https://arxiv.org/abs/2505.17589), [OmniVoice](https://huggingface.co/k2-fsa/OmniVoice), [Fish Audio S2 Pro](https://huggingface.co/fishaudio/s2-pro), [F5-Spanish](https://huggingface.co/jpgallegoar/F5-Spanish)
* [TTSDS2](https://arxiv.org/abs/2506.19441), [ClonEval](https://arxiv.org/abs/2504.20581), [arXiv 2603.10904](https://arxiv.org/abs/2603.10904)
* [Seed-VC](https://github.com/Plachtaa/seed-vc), [RTFree-F5](https://arxiv.org/abs/2606.20266), [Cross-Lingual F5-TTS](https://arxiv.org/abs/2509.14579)
