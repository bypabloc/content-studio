# Rendimiento de inferencia en 8 GB, en Windows nativo (diciembre de 2026)

Investigación del 2026-12-01. Hoy cada trabajo lanza un proceso nuevo en el venv del motor (`common/process.use_venv`): importa torch, carga los pesos, genera y sale. El equipo es una RTX 4060 Laptop (Ada, bf16 y fp8) con un modelo a la vez.

## 1. Arranque en frío

* La carga de pesos es un costo real: 15 GB tardan 48 s con el cargador por defecto de safetensors, y 14 s con un cargador paralelo ([NVIDIA](https://developer.nvidia.com/blog/reducing-cold-start-latency-for-llm-inference-with-nvidia-runai-model-streamer)). fastsafetensors mide de 4,8 a 7,5 veces más rápido en NVMe ([arXiv 2505.23072](https://arxiv.org/abs/2505.23072)).
* ComfyUI no fija modelos en la VRAM: por defecto los mueve a RAM para recargarlos rápido.
* **No hay una medición pública** de «proceso persistente frente a uno por trabajo» en este hardware. Primero se mide aquí: importar, cargar, primer audio y total, en el log de cada trabajo. Con esa línea base se decide el worker persistente.

## 2. Aceleración por motor

| Motor | Medido | Fuente |
| :--- | :--- | :--- |
| Qwen3-TTS 0.6B | **En una RTX 4060 con Windows**: RTF de 0,23 a 2,26 con CUDA graphs; primer audio de 2,7 s a 413 ms. El 1.7B queda en RTF 1,83 y 460 ms | [faster-qwen3-tts 0.5.4](https://pypi.org/project/faster-qwen3-tts/) (MIT, 2026-10-05) |
| VoxCPM2 | RTF ~0,30 (PyTorch) y ~0,13 (Nano-vLLM) en una RTX 4090; ~8 GB | [card](https://huggingface.co/openbmb/VoxCPM2) |
| Chatterbox | Fork en streaming: RTF 0,5 y 0,47 s al primer trozo (4090). Turbo usa ~2,3 GB | Comunidad y [NVIDIA](https://docs.nvidia.com/ace-for-games/chatterbox-tts/nvigi-chatterbox-model-card.html) |
| CosyVoice 3 | RTF ~0,11 con TensorRT-LLM (Linux) | [runtime triton_trtllm](https://gitcode.com/AdaMatrix/CosyVoice/blob/main/runtime/triton_trtllm/README.Cosyvoice3.md) |
| ACE-Step 1.5 | Entre los niveles de 6 a 8 y de 8 a 12 GB: LM de 0,6B, INT8, offload y compile activos | [GPU_COMPATIBILITY](https://raw.githubusercontent.com/ace-step/ACE-Step-1.5/HEAD/docs/en/GPU_COMPATIBILITY.md) |
| HeartMuLa 3B | ~13 a 15 GB en bf16; no cabe sin offload | Comunidad (NF4) |

* `torch.compile` en Windows necesita `triton-windows`; el repo original se archivó el 2026-02-18 y pasó a `triton-lang/triton-windows`. La versión se fija según el torch de cada receta.
* FlashAttention en Windows solo existe en wheels de la comunidad.

## 3. faster-whisper

| large-v2, 13 min, RTX 3070 Ti 8 GB | Tiempo | VRAM |
| :--- | :--- | :--- |
| Sin batch, int8 | 59 s | 2,9 GB |
| Sin batch, fp16 | 63 s | 4,5 GB |
| `BatchedInferencePipeline`, batch 8, int8 | **16 s** | 4,5 GB |
| `BatchedInferencePipeline`, batch 8, fp16 | 17 s | 6,1 GB |

Fuente: [README de faster-whisper](https://github.com/SYSTRAN/faster-whisper). El pipeline con batch es un reemplazo directo y trae el VAD (Silero) activo. Hoy `transcription/transcribe_main.py` usa `WhisperModel` sin batch e `int8_float16`.

## 4. GPU que no son NVIDIA

ROCm en Windows es una preview solo para Radeon RX 7000 y 9000. DirectML y OpenVINO tienen evidencia de la comunidad. No aplican a este equipo, y la lista de motores sigue siendo de CUDA.

## 5. Propuesta para content-studio

| Prioridad | Qué | Estado |
| :--- | :--- | :--- |
| 1 | **Tiempos por fase en el log de cada trabajo** (importar, cargar el modelo, generar, total, VRAM pico) como línea base | Spec |
| 2 | **faster-whisper con `BatchedInferencePipeline`** en transcripción, limpiador y evaluación, con el mismo texto y tiempos de palabra | Spec |
| 3 | **Qwen3-TTS con CUDA graphs** (`faster-qwen3-tts`), medido contra el actual: RTF, VRAM, WER y escucha | Spec |
| 4 | Worker persistente por motor, solo si la medición de la prioridad 1 muestra que el arranque pesa | [02-next](../../process/02-next/README.md) |
| 5 | `torch.compile` con `triton-windows` en ACE-Step | [02-next](../../process/02-next/README.md) |

## Fuentes

* [faster-qwen3-tts](https://pypi.org/project/faster-qwen3-tts/), [faster-whisper](https://github.com/SYSTRAN/faster-whisper), [Qwen3-TTS](https://arxiv.org/abs/2601.15621)
* [ACE-Step GPU_COMPATIBILITY](https://raw.githubusercontent.com/ace-step/ACE-Step-1.5/HEAD/docs/en/GPU_COMPATIBILITY.md), [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2)
* [triton-windows](https://github.com/woct0rdho/triton-windows), [Comfy Dynamic VRAM](https://blog.comfy.org/p/dynamic-vram-in-comfyui-saving-local)
* [ROCm en Windows](https://rocm.docs.amd.com/projects/install-on-windows/en/docs-7.2/about/releasenotes.html)
