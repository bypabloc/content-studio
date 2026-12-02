---
modulo: asistente
actualizada: 2026-12-02
---

# Asistente (LLM local)

## Qué resuelve

Sugerencias con un LLM local que el usuario acepta o descarta: revisar el guion, traducir y corregir subtítulos, describir la música en español y preparar la publicación de un video. Nada cambia sin que el usuario lo acepte.

## Qué hace hoy

- Runtime: `llama-server` de llama.cpp (`b12676`, CUDA 12.4), con la receta `llama-cpp` y un GGUF Q4_K_M por modelo: `qwen3.5-9b` (★) y `gemma-4-e4b`, los dos Apache 2.0, con el thinking apagado (`enable_thinking: false`; Gemma 4 E4B piensa aunque el sistema no lleve `<|think|>`). Se instalan desde Motores (grupo «Asistente»).
- Proveedores (spec 042): cada grupo de tareas (`script`, `music`, `subtitles`, `publish`, `general`) usa `llm.provider.<grupo>`: `local` (llama.cpp, por defecto), `claude` (`claude -p` aislado, suscripción Pro/Max), `codex` (`codex exec`, ChatGPT Plus/Pro, solo uso personal) o `agy` (Antigravity CLI, cuenta de Google), y `chatgpt` (Sign in with ChatGPT con la cuenta del usuario y la Responses API, experimental, spec 044). La app lanza el CLI oficial que el usuario instaló y con el que inició sesión; nunca lee sus credenciales. Para `chatgpt`, la app inicia sesión por OAuth con PKCE en el navegador y guarda los tokens cifrados con DPAPI en `secret.chatgpt.account` (no salen por `/settings`); el access se refresca solo, de a un proceso. El modelo de cada uno va en `llm.model.<proveedor>`; `studio llm providers` da su estado.
- Cola: trabajos `llm.<tarea>` con recurso `gpu` si el proveedor es `local` y `cpu` si es de suscripción (no toman el candado de la GPU). El worker arranca `llama-server` con la primera tarea y lo apaga antes de otro trabajo de GPU. Tras una tarea lo deja caliente, con el turno, hasta `llm.idle_seconds` (2 min).
- Cliente HTTP con JSON schema y validación en código: un reintento con el error, y si no, `llm_invalid_output`, con lo que falló en el log del trabajo.
- Tareas:
  - `script_review`: descarta lo que empeora el lint, deja cifras o cambia la idea.
  - `music_caption`: tonalidades del catálogo, 30–300 BPM y «no vocals».
  - `subtitles_translate` (la pista se exporta como `<id>-<nombre>.<idioma>.srt` y se elige en el selector «Pista»), `subtitles_correct` (glosario, conserva los tiempos) y `subtitles_keywords` (la palabra manda sobre el índice y debe tener contenido).
  - `script_audit` (spec 055): nota de 1 a 10, gancho y hallazgos por párrafo (gancho, claridad, ritmo, estructura, afirmaciones, duración, tono); la duración la calcula `script_lint`.
  - `job_diagnose` (spec 055, grupo `general`): causa, pasos y si reintentar sirve, con el error y las últimas 200 líneas del log del trabajo.
  - `script_draft` (spec 056): guion desde un tema y una duración (15–600 s), sin cifras y a ±35 % de la duración pedida, medido con `script_lint`.
  - `motion_props` (spec 056): los textos de una composición de motion (solo props de texto y listas de textos de su esquema).
  - `library_tags` (spec 056, grupo `general`): de 1 a 6 etiquetas y un título para un ítem, con la grafía de las etiquetas existentes.
  - `publish`: límites por plataforma (la descripción se corta en una oración si se pasa) y capítulos de YouTube en `m:ss`, llevados al inicio de un segmento real.
- UI: Ajustes > Asistente elige el proveedor de cada grupo de tareas y muestra una tarjeta por CLI (instalado, sesión, plan, modelo, comando para iniciar sesión y, en Codex, el aviso de uso personal); los botones de IA usan el proveedor de su tarea y, sin sesión, llevan a Ajustes (spec 043). La tarjeta «ChatGPT (con tu cuenta)» tiene «Continue with ChatGPT», el estado del login y «Cerrar sesión»; ChatGPT solo se ofrece por tarea con el uso del plan aprobado (spec 044). «Revisar con IA» (diff por párrafo), «Describir en español», herramientas del editor de subtítulos, «Publicar» en el detalle de la Biblioteca, Ajustes > Asistente e indicador en la cola. Con el asistente apagado no aparece ningún botón de IA.
- Chat (spec 057): la sección «Asistente» guarda conversaciones (`chats`, migración 11) con un trabajo, un ítem o un texto como contexto; cada turno es un trabajo `llm.chat` del grupo `general` que manda los últimos 20 mensajes (24 000 caracteres como máximo). La respuesta puede proponer hasta tres acciones con las herramientas de contenido del MCP (narrar, música, transcribir, limpiar, convertir, motion), validadas con `build_job`; cada una se encola solo con «Ejecutar». «Seguir en el chat» abre una conversación desde el diagnóstico de un trabajo.
- Cuota (spec 058): cada tarjeta de proveedor muestra lo último que se supo de su ventana de uso (`llm.quota.<proveedor>`): Codex con `account/rateLimits/read`, Claude con el `rate_limit_event` de `stream-json` y ChatGPT cuando se agota. Varias cuentas de ChatGPT: la activa la usan todas las tareas; las demás quedan guardadas (DPAPI) y se activan o quitan desde la tarjeta.
- CLI: `studio llm script-review|script-audit|script-draft|music-caption|motion-props|tags|diagnose|chat`. Comparar modelos: `python -m devtools llm-eval`, sobre 50 casos en español.

## Dónde vive

- `server/src/content_studio/llm/` (`models`, `client`, `schema`, `runtime`, `prompts/`, `tasks/`, `task_main`, `providers/`, `chatgpt/`), `common/dpapi.py`, `jobs/llm_warm.py`, `api/routes/llm.py`, `api/routes/llm_chatgpt.py`, `api/routes/llm_chats.py`, `db/chats.py` y `services/llm_task.py`.
- `client/src/features/assistant/` (`ProviderTasks`, `ProviderCard`, `ChatgptCard`), `client/src/features/chat/` y los componentes de cada sección; `GET /llm/providers`; `devtools/llm_eval.py` y `tests/llm_eval/cases.jsonl`.

## Rendimiento medido (24/11/2026, RTX 4060 Laptop de 8 GB, ★ Qwen3.5 9B)

| Tarea | Tiempo, con la carga | Datos |
| :--- | ---: | :--- |
| Describir música | 6 s | una descripción |
| Revisar guion | 24 s | 4 párrafos |
| Traducir subtítulos | 30 s | 42 cues al portugués |
| Corregir con glosario | 38 s | 42 cues |
| Palabras clave | 40 s | 42 cues |
| Publicar | 31–47 s | YouTube y Reels, video de 2:12 |

Cargar el modelo tarda unos 2 s. VRAM pico 7,8 GB con el escritorio abierto; tras 2 min sin uso el server se apaga y suelta el turno. Antes de un trabajo de GPU (narración o música), el worker lo apaga: nunca hay dos modelos a la vez.

## Historial

- 2026-12-02: verificación integral del lote 055–058 (spec 059): 17 de 18 combinaciones de tarea y proveedor terminaron con Claude, Codex y ChatGPT (entre 10 y 37 s; falta `library_tags` con ChatGPT porque la biblioteca del equipo está vacía). El modelo local auditó un guion en 26 s con la carga. `app-check` real (escenario `059-asistente`): escribir con IA, auditar y chatear con Claude, y la cuota de Claude y de Codex en Ajustes, en 97 s.

- 2026-12-02: cuota visible y varias cuentas de ChatGPT (spec 058); medido: Codex 2 % de la ventana de 5 horas y 1 % de la semanal; Claude informa la ventana semanal sin porcentaje.

- 2026-12-02: chat del asistente con conversaciones, contexto y acciones (spec 057); medido: un turno con Claude que propuso convertir un archivo a MP3, 10 s; un turno con ChatGPT, 9 s; el segundo turno con Codex usó el historial de la conversación.

- 2026-12-02: «Escribir con IA» en Narración, «Llenar con IA» en Motion y «Sugerir etiquetas» en la Biblioteca (spec 056); medido en paralelo con ChatGPT, Claude y Codex: 11 s (un guion de 45 s pedidos salió de 50 s, sin avisos del linter).

- 2026-12-02: «Auditar con IA» en Narración y «Diagnosticar» en los trabajos con error de la cola (spec 055); medido: auditar un guion de tres párrafos con ChatGPT y Claude en paralelo, 26 s; diagnosticar con ChatGPT y Codex, 17 s.

- 2026-12-01: primer login real con ChatGPT: seis tareas en 44 s con la cuenta Plus; la página del callback tiene el estilo de la app, éxito o error según el canje, y la tarjeta muestra la cuenta sin plan porque OpenAI no lo informa (spec 045).

- 2026-12-01: Sign in with ChatGPT experimental (spec 044) y verificación integral del lote 042–044: las seis tareas reales terminaron con Claude (44 s en total), Codex (53 s) y Antigravity (177 s); el modelo local revisó el guion en 17 s y describió la música en 8 s; `chatgpt` sin login responde `llm_not_logged_in` al instante (login real pendiente).

- 2026-12-01: proveedor por tarea en Ajustes y en los botones de IA (spec 043); `app-check` real con «Revisar con IA» por Claude en 28 s.

- 2026-12-01: proveedores de suscripción (spec 042). Medido con la tarea real: guion 12/18/52 s, música 6/9/16 s, corregir subtítulos 4/8/17 s y publicar 21/21/117 s con Claude, Codex y Antigravity.

- 2026-11-24: asistente local con cuatro funciones y prueba de modelos; ★ Qwen3.5 9B tras apagar el thinking de Gemma (spec 021).
- 2026-11-24: verificación integral (023): «Revisar con IA» descarta los párrafos que quitan tildes.
