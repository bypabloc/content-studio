# Content Studio

Estudio de audio y video **local** para crear contenido en Windows 11: narración con voz clonada, música de fondo instrumental, limpieza de silencios, subtítulos, transcripción con hablantes, mezcla, conversión y edición. Todo corre en tu equipo, pensado para una GPU NVIDIA de 8 GB (RTX 4060 Laptop): sin nube, sin cuotas y sin subir tus audios a ningún servicio.

Se usa de tres formas, con los mismos servicios por debajo:

| Forma | Para qué |
| :--- | :--- |
| **App de escritorio** (Tauri) | Trabajar con ventanas: editor de guion, cola en vivo, revisión de cortes, editor de subtítulos y de audio |
| **CLI `studio`** | Automatizar desde la terminal, sin menús ni preguntas |
| **API local y MCP** | Que otros programas o asistentes de IA pidan narraciones, música o conversiones sin abrir la app |

## Qué hace

| Módulo | Qué resuelve | Detalle |
| :--- | :--- | :--- |
| Narración | Voz en off en español neutro latinoamericano clonando una voz de referencia, con 12 estilos, evaluación con whisper y regeneración por párrafo | [narration.md](docs/process/01-done/narration.md) |
| Voces | Perfiles propios grabados en la app o importados de un audio, y un catálogo de voces libres (CC0 o dominio público) | [voices.md](docs/process/01-done/voices.md) |
| Música | Música de fondo **siempre instrumental** por estilo, con duración exacta y variantes para comparar | [music.md](docs/process/01-done/music.md) |
| Mezcla | Música bajo la voz con ducking, sonoridad final (LUFS) y video opcional | [mix.md](docs/process/01-done/mix.md) |
| Limpiador | Quita los silencios entre palabras de un audio o video, con revisión de cada corte en una línea de tiempo | [cleaner.md](docs/process/01-done/cleaner.md) |
| Transcripción y hablantes | Texto de un audio o video con faster-whisper y, con pyannote, quién habla y cuándo | [transcription.md](docs/process/01-done/transcription.md) · [diarization.md](docs/process/01-done/diarization.md) |
| Subtítulos | Desde una transcripción, el limpiador, una narración o un SRT/VTT; editor, estilos, quemado en el video y traducción | [subtitles.md](docs/process/01-done/subtitles.md) |
| Convertir y normalizar | Formatos estándar, presets de redes con encuadre, GIF y normalización de sonoridad en dos pasadas con A/B | [convert.md](docs/process/01-done/convert.md) |
| Recortar, unir y dividir | Recortes, uniones con fundido cruzado y divisiones de audio y video | [edit.md](docs/process/01-done/edit.md) |
| Editor | Edición no destructiva con proyectos, pistas, marcadores, grabación y exportación | [editor.md](docs/process/01-done/editor.md) |
| Biblioteca | Salidas y carpetas vigiladas con búsqueda, etiquetas, proyectos y espacio en disco | [library.md](docs/process/01-done/library.md) |
| Asistente | Sugerencias con un LLM local (llama.cpp) para el guion, los subtítulos, la música y la publicación | [llm.md](docs/process/01-done/llm.md) |
| Integraciones | Servidor MCP por stdio y acceso desde la red local con PIN y TLS | [integrations.md](docs/process/01-done/integrations.md) |
| Motores y almacenamiento | Instalación bajo demanda de cada motor con recetas fijadas, en la carpeta que elijas | [engines.md](docs/process/01-done/engines.md) |
| Instalador | Instalador por usuario (sin administrador) que se actualiza solo desde GitHub Releases | [installer.md](docs/process/01-done/installer.md) |

## Modelos y licencias

Cada motor vive en su propio venv, se instala desde **Ajustes > Motores** (o `studio engines`) y solo se carga uno a la vez en la GPU.

| Uso | Motores | Licencia |
| :--- | :--- | :--- |
| Narración | VoxCPM2, Qwen3-TTS (0.6B y 1.7B) | Apache 2.0 |
| Narración | Chatterbox | MIT |
| Narración | CosyVoice 3 | Apache 2.0, pero su tarjeta dice «academic purposes»: revísala antes de un uso comercial |
| Narración | OmniVoice (CC-BY-NC), IndexTTS (bilibili Model Use License) | **No comerciales** |
| Música | ACE-Step 1.5 (MIT), HeartMuLa (Apache 2.0) | Uso comercial permitido |
| Asistente | llama.cpp (MIT) con Gemma 4 E4B o Qwen3.5-9B (Apache 2.0) | Uso comercial permitido |
| Transcripción y hablantes | faster-whisper, pyannote | — |

La lista vigente está en [`narration/engines/registry.py`](server/src/content_studio/narration/engines/registry.py). **Clona solo voces con permiso de su dueño.**

## Instalación

### Como usuario

Descarga el instalador de la última versión en [Releases](https://github.com/bypabloc/content-studio/releases). No pide permisos de administrador; el primer arranque prepara Python y el entorno con el `uv` incluido, y luego la app se actualiza sola. FFmpeg y Git se detectan en el PATH y, si faltan, la app ofrece instalarlos con winget.

Requisitos: Windows 11 y, para los motores de GPU, una NVIDIA compatible (los motores aptos para CPU funcionan sin ella). Los modelos se guardan por defecto en `%LOCALAPPDATA%\Content Studio\engines`, y la carpeta se cambia desde **Ajustes > Almacenamiento**.

### Como desarrollador

Requisitos: [uv](https://docs.astral.sh/uv/), [bun](https://bun.sh/), Rust con `cargo` (para Tauri), FFmpeg y Git.

```bash
git clone https://github.com/bypabloc/content-studio.git
cd content-studio
uv sync                                   # server (Python 3.15, ver .python-version)
bun install                               # client
git config core.hooksPath .git-hooks      # hooks de calidad, una vez por clon
bun run --cwd client tauri dev            # abre la app y levanta el server
```

## Uso rápido con `studio`

```bash
uv run studio --help                      # subcomandos; cada uno tiene su --help
uv run studio engines --help              # instalar, verificar, reparar y desinstalar motores

uv run studio narration tts --model qwen-0.6b --style expert --voice yesid --text "Hola, bienvenidos."
uv run studio music --model acestep --style lofi-chill --duration 30
uv run studio clean charla.mp4            # propone cortes de silencio (--auto renderiza sin revisar)
uv run studio convert charla.wav --target mp3 --option vbr=2
uv run studio diarize charla.wav --speakers 2

uv run studio jobs list --kind music      # cola: también jobs cancel ID y jobs retry ID
uv run studio library list --kind music   # biblioteca de salidas
uv run studio inbox add DIR --kind media.convert --param target=mp3   # carpeta de entrada vigilada
```

Cada trabajo se encola en `var/content-studio.db` y deja su resultado en `out/<tipo>/<AAAA-MM-DD>-<id>-<slug>/` con un `params.json`; su log queda en `logs/jobs/<id>.log`. El formato del guion de narración (pausas, estilos, marcas) está en [formato-guion.md](server/data/narration/docs/formato-guion.md).

### API, MCP y red local

```bash
uv run studio api up                      # server compartido en 127.0.0.1:41830 (token Bearer); api status|down|token
uv run studio serve --port 8000 --token T # API con el worker de la cola
uv run studio mcp config --client claude-code   # configuración MCP para un asistente
```

- API: catálogo, ajustes, trabajos, archivos y progreso por SSE; errores en español, inglés o portugués según `Accept-Language`.
- MCP: [docs/operations/mcp.md](docs/operations/mcp.md). Red local (apagada por defecto, con PIN y TLS): [docs/operations/lan.md](docs/operations/lan.md).

## Arquitectura

```text
content-studio/
├── client/                    app de escritorio: Tauri 2, React 19, Tailwind 4, TanStack Query
├── server/
│   ├── src/                   todo el código Python, en el paquete content_studio
│   │   ├── cli/               argparse de studio
│   │   ├── api/               FastAPI + SSE, token Bearer
│   │   ├── jobs/  services/   cola SQLite, worker y un servicio por tipo de trabajo
│   │   ├── narration/ music/  motores TTS y de música (Factory Method + registro)
│   │   ├── clean/ media/ editor/ subtitles/ transcription/ diarization/ llm/
│   │   ├── engines/           recetas versionadas e instalación de venvs y modelos
│   │   ├── mcp_server/        herramientas MCP
│   │   └── messages/          textos de la UI y la API en es, en y pt
│   ├── data/                  docs, voces, catálogos y referencias de narración y música
│   └── tests/
├── tests/                     e2e (Playwright), validadores y evaluación del LLM
├── devtools/                  herramientas del flujo de trabajo (worktrees, turno de GPU, app-check, release)
└── docs/                      estado del proyecto, specs, investigaciones y operaciones
```

Principios:

- **Dos capas**: el CLI, los parsers y los catálogos solo usan la stdlib; torch y los motores se importan dentro de las funciones y se relanzan en el venv de cada motor, así `--help` funciona sin instalar nada pesado.
- **Un modelo a la vez en la GPU**: un candado compartido entre la app, el CLI y el worker evita desbordar los 8 GB de VRAM.
- **Recetas fijadas**: cada motor declara paquetes, versiones y revisiones exactas, para que la instalación sea reproducible.
- **Tres idiomas**: la UI y los errores de la API salen de un catálogo único en español, inglés y portugués.

## Pruebas

```bash
python -m devtools test-runner --type=all   # todas las etapas de calidad sin GPU: lint, ortografía, validadores, unit, i18n…
uv run pytest                               # tests y doctests del server
uv run pytest -m local                      # además, cada venv de motor importa su librería
bun run --cwd client test                   # tests del client (vitest)
python -m devtools test-runner --type=e2e   # Playwright sobre la app construida
python -m devtools app-check run            # abre la app real aislada y recorre sus secciones
```

## Contribuir

- Ramas desde `dev` con prefijo (`feature/`, `fix/`, `docs/`…) y PR a `dev`; `main` recibe solo versiones publicadas. Detalle en [git-workflow.md](.agents/rules/git-workflow.md).
- Commits en español con Conventional Commits (`feat:`, `fix:`, `docs:`…).
- Los cambios grandes empiezan con una spec en [docs/specs/](docs/specs/README.md) y se implementan con TDD.
- Las instrucciones para agentes de IA (Claude Code, Codex, Antigravity) están en [AGENTS.md](AGENTS.md) y [.agents/](.agents/).

## Documentación

| Tema | Dónde |
| :--- | :--- |
| Estado del proyecto, hoja de ruta y pendientes | [docs/process/](docs/process/README.md) |
| Narración: uso, flags, rendimiento y problemas conocidos | [server/data/narration/README.md](server/data/narration/README.md) |
| Música: uso, estilos e investigación | [server/data/music/README.md](server/data/music/README.md) · [INVESTIGACION.md](server/data/music/INVESTIGACION.md) |
| Grabar voces de referencia | [server/data/narration/docs/scripts/README.md](server/data/narration/docs/scripts/README.md) |
| Publicar una versión | [docs/operations/release.md](docs/operations/release.md) |
| Investigaciones (modelos, rendimiento, integraciones) | [docs/research/](docs/research/) |
