# Decisiones y lo que se revisa antes de pasar a `main`

Aquí va cada decisión que un agente tomó solo al ejecutar una spec (la opción correcta, no la más rápida) y todo lo que hay que aplicar o revisar **antes** de publicar en `main`: un venv nuevo que instalar, un modelo que descargar, una licencia que confirmar para uso comercial, un paso manual. Cada ficha se borra al aplicarla, en un PR a `dev`, con su fila. Lo que se revisa **después** va en [`../PENDING/`](../PENDING/README.md).

Nombre: `<spec>-<tema>.md` (sin spec, `<tema>.md`). Formato:

```markdown
# <spec>: <decisión en una línea>

- **Contexto**: qué se encontró y por qué hubo que elegir.
- **Elegida**: la opción y su motivo (la correcta, no la más rápida).
- **Descartadas**: cada alternativa y por qué no.
- **Cómo revertir**: commit o pasos para volver atrás.
- **Cómo comprobarla**: comando o prueba que la confirma.
- **Pendiente**: ficha de `../PENDING/` si deja trabajo para después.
```

| Ficha | Qué | Antes de |
| :--- | :--- | :--- |
| [firma-y-traducciones](firma-y-traducciones.md) | Firma de código del instalador (SmartScreen) y revisión humana de `en.json` y `pt.json` | Difundir el instalador |
| [verificacion-app-instalada](verificacion-app-instalada.md) | Instalar encima, actualizar desde una versión anterior, UAC y red local desde otro equipo, inicio con Windows y hablantes con un clip real | `main` |
| [licencias-indextts-omnivoice](licencias-indextts-omnivoice.md) | IndexTTS y OmniVoice sin verificar hasta que se acepte su licencia no comercial | `main` |
| [heartmula-canta](heartmula-canta.md) | HeartMuLa canta con todo prompt probado (voz de -1 a -11 dB): ahora se avisa «puede cantar»; quitarlo pide una spec y el permiso del usuario. Su venv local (3.10) no arranca | `main` |
| [042-proveedores-suscripcion](042-proveedores-suscripcion.md) | El asistente usa Claude, Codex y Antigravity con la suscripción del usuario por sus CLIs: releer los términos antes de publicar | `main` |
| [055-asistente-auditar-diagnosticar](055-asistente-auditar-diagnosticar.md) | Auditar el guion y diagnosticar trabajos: duración por código, contexto del log en `prepare` y grupo `general` | `main` |
| [056-crear-con-ia](056-crear-con-ia.md) | Guion desde un tema validado con el linter, solo props de texto en motion y etiquetas con la grafía existente | `main` |
| [057-chat-del-asistente](057-chat-del-asistente.md) | Chat con historial en `chats`, cada turno en la cola y acciones en el JSON validadas con `build_job`; el usuario las ejecuta | `main` |
| [058-cuentas-y-cuota](058-cuentas-y-cuota.md) | Cuota por lo que informa cada CLI (Codex en `status`, Claude por `stream-json`, ChatGPT al agotarse) y varias cuentas de ChatGPT con una activa | `main` |
| [044-sign-in-chatgpt-experimental](044-sign-in-chatgpt-experimental.md) | Sign in with ChatGPT es una preview de OpenAI; decisiones de la implementación | Quitarle «Experimental» |
| [barrido-2026-12](barrido-2026-12.md) | Decisiones del agente al cerrar PENDING y WARNING: ondas con el tema, Mica y regresión visual descartadas, `geist` fuera, limitador en la mezcla | Revisar al publicar |
| [qwen-cuda-graphs](qwen-cuda-graphs.md) | Qwen3-TTS 13 veces más rápido con `faster-qwen3-tts`; cambia el stack del motor y hay que reinstalarlo | Decidir el cambio |
| [048-motion-base](048-motion-base.md) | Node 24.23.0 y versiones fijadas para Remotion, `studio engines` en su módulo, licencia aceptada antes de instalar y la skill oficial copiada | `main` |
| [049-estilo-a-tema](049-estilo-a-tema.md) | Los cortes por paneo se detectan como huecos vacíos (ffmpeg `scene` no los ve); paleta con píxeles reales y fondo de sonido a -70 dB | `main` |
| [050-motion-audio](050-motion-audio.md) | Música a 0,18 con fundidos y sin ducking, reglas de los subtítulos y normalización solo con narración: el balance lo confirma la escucha | `main` |
| [052-motion-mcp](052-motion-mcp.md) | Herramientas MCP de motion, `motion.render` en `studio_submit_job` y `words.json` en las salidas de un trabajo | `main` |
| [051-motion-ui](051-motion-ui.md) | Bundle en caché sin medios y copiado por trabajo, licencia guardada desde Motores, grupo Motion en Motores y props con su nombre del catálogo | `main` |
