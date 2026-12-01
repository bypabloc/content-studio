---
prioridad: 02
estado: PEN
---

# Publicar en redes desde la app (OAuth)

- **Objetivo**: conectar las cuentas del usuario y, desde «Publicar» de la Biblioteca, subir el video con los títulos, descripción y hashtags que ya sugiere el asistente; además, ver métricas, importar los metadatos propios y responder comentarios.
- **Alcance**: YouTube primero (sin broker); después TikTok, Meta (Facebook, Instagram, Threads) y LinkedIn con un broker; X solo con un modelo de costos. Fuera: descargar los videos de las redes (las APIs no lo permiten).
- **Qué lo habilita hoy**: `llm/tasks/publish.py` y `llm/platforms.json` (metadatos por plataforma), `features/library/PublishTab.tsx`, la cola de trabajos (`services/`) para subidas largas y programadas, el server en loopback (spec 028) y `tauri-plugin-opener`. La investigación y la PoC están en [`docs/research/oauth-redes-sociales/`](../../research/oauth-redes-sociales/README.md).
- **Dependencias**: las cuentas de desarrollador de cada red a nombre del proyecto, un dominio propio con política de privacidad y términos, y (para todo lo que no es YouTube ni X) el broker.
- **Preguntas abiertas**:
  - ¿Se acepta un broker en la nube (Cloudflare Worker u otro) como excepción a `stack.md` §5? Sin él, solo YouTube y X.
  - ¿Qué dominio, política de privacidad y entidad legal se usan para las revisiones (Business Verification de Meta, organización para LinkedIn)?
  - X: ¿quién paga los créditos y con qué tope por usuario?
  - Threads e Instagram con Instagram Login: ¿se acepta alojar el video en una URL pública temporal?
  - ¿Programación local con el equipo encendido, o solo en las redes que la ofrecen (YouTube, Páginas)?
