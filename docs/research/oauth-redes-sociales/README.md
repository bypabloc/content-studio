# OAuth de redes sociales: publicar, métricas, importar y comentarios (noviembre de 2026)

Investigación del 2026-11-30. La pregunta: qué hace falta para que content-studio conecte las cuentas del usuario en YouTube, Facebook, Instagram, Threads, TikTok, X y LinkedIn y, desde la app, **publique** videos (título, descripción, hashtags, miniatura, programación), **lea métricas**, **importe** el contenido propio y **lea y responda comentarios**. La app se distribuye con el instalador público, así que cuentan las revisiones de cada red, las cuotas compartidas y dónde vive el *client secret*.

**Método**: una ronda de investigación por red (documentación oficial, foros, issues y código de ejemplo) y una segunda ronda que leyó la fuente primaria de cada punto dudoso. Lo marcado **no verificado** no se confirmó en una fuente primaria. Pruebas de concepto en [`poc/`](poc/) (17 escenarios en verde; ver [09](09-pruebas-de-concepto.md)).

## Índice

| Archivo | Tema |
| :--- | :--- |
| [01-arquitectura-escritorio.md](01-arquitectura-escritorio.md) | RFC 8252, PKCE, RFC 9700, loopback, broker, tokens en Windows, librerías y cómo lo hacen otros |
| [02-youtube.md](02-youtube.md) | Google OAuth, Data API v3, Analytics, verificación y auditoría de cuota |
| [03-meta-facebook-instagram.md](03-meta-facebook-instagram.md) | Facebook Login e Instagram Login, Reels, Páginas, insights, comentarios, App Review |
| [04-threads.md](04-threads.md) | Threads API |
| [05-tiktok.md](05-tiktok.md) | Login Kit for Desktop, Content Posting API, Display API y la auditoría |
| [06-x.md](06-x.md) | X API v2, OAuth 2.0 con PKCE y pay-per-use |
| [07-linkedin.md](07-linkedin.md) | Share on LinkedIn, Community Management, Videos y Posts API |
| [08-revisiones-y-cumplimiento.md](08-revisiones-y-cumplimiento.md) | Lo que piden todas las revisiones y lo que la app debe hacer |
| [09-pruebas-de-concepto.md](09-pruebas-de-concepto.md) | PoC sin credenciales: cómo correrla, resultados y qué queda por probar con cuentas reales |

## Resumen

| Red | ¿Broker? | Revisión para el público | Publicar | Métricas | Importar | Comentarios | Costo |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **YouTube** | **No** (cliente público + PKCE + loopback) | Verificación de scopes sensibles (≤ 10 días) y auditoría para subir la cuota | Sí: reanudable, `publishAt`, miniatura, Shorts por formato | Sí (Analytics) | Metadatos y subtítulos; **el archivo no** | Sí | Gratis; **100 subidas/día por proyecto**, compartidas |
| **Facebook (Páginas)** | **Sí** | Business Verification + App Review por permiso | Sí, reanudable y programable | Sí (`video_insights`) | Metadatos | Sí | Gratis |
| **Instagram** (cuentas profesionales) | **Sí** | Ídem | Reels por contenedor; desde el disco solo con Facebook Login for Business, si no, URL pública | Sí | Metadatos (`media_url` a veces) | Sí | Gratis; 100 posts/24 h |
| **Threads** | **Sí** | App Review | Solo desde **URL pública** | Sí | Sí | Sí (ocultar, responder) | Gratis |
| **TikTok** | **Sí** (secret en canje y refresh) | **Auditoría**: sin ella todo sale privado y 5 usuarios/día | Sí, por trozos; directo o a la bandeja; sin programación | Sí (`video.list`, solo públicos) | Metadatos; **el archivo no** | **No hay API** | Gratis |
| **X** | **No** (cliente público + PKCE) | Ninguna formal | Sí, por partes; sin programación | Sí (no públicas solo 30 días) | Sí | Sí (búsqueda por `conversation_id`) | **Pago por uso**: 0,015 USD por post, 0,20 con URL |
| **LinkedIn** | **Sí** (secret, redirect HTTPS) | Share on LinkedIn (miembros); Community Management solo para organizaciones legales | Sí, por partes | Miembros sí (`r_member_postAnalytics`) | Restringido | Leer: restringido | Gratis |

## Hallazgos que cambian el diseño

1. **Hace falta un broker** para 5 de las 7 redes: Meta (Facebook, Instagram, Threads), TikTok y LinkedIn exigen `client_secret` en el canje, y un secret dentro del instalador no es secreto (RFC 8252 §8.5). El broker es un servicio en la nube mínimo y sin estado; choca con «sin servicios en la nube» de `stack.md` §5, así que es la **primera decisión** de la spec. Sin broker solo quedan YouTube y X.
2. **«Trae tu propia app» no sirve para el instalador**: X lo prohíbe y las demás no aprobarían ese modelo para un producto. Solo sirve para uso personal.
3. **Las cuotas son del proyecto, no del usuario**: YouTube da 100 subidas por día al proyecto entero; X cobra a la cuenta del desarrollador cada post de cada usuario. Con muchos usuarios, YouTube necesita auditoría y X necesita un modelo de costos.
4. **Importar el archivo de video no es posible** en YouTube ni en TikTok, y en Instagram solo a veces. «Importar» queda en metadatos, portadas, subtítulos (YouTube) y métricas.
5. **TikTok no tiene API de comentarios** para creadores; LinkedIn la restringe para miembros.
6. **Programar**: solo YouTube (`publishAt`) y Páginas de Facebook (`scheduled_publish_time`) lo hacen del lado de la red; en el resto, la cola local publica a la hora, con el equipo encendido.
7. **Tokens con rotación** (X, TikTok): guardar el par nuevo antes de usar el access y un lock por cuenta; la PoC muestra que un refresh viejo revoca la sesión.
8. **Tokens en Windows**: DPAPI para el JSON de tokens en la base; el Administrador de credenciales tiene un tope de 2560 bytes (medido: 2561 falla con el error 1783).
9. **Divulgación de IA**: content-studio genera voz clonada y música: todas las APIs tienen un campo para marcarlo y hay que usarlo siempre.

## Propuesta de orden

| Fase | Qué | Por qué |
| :--- | :--- | :--- |
| 1 | YouTube: conectar (PKCE + loopback en el server), subir con metadatos de «Publicar», miniatura, `publishAt`, métricas y comentarios | Sin broker y gratis; la verificación de Google se pide en paralelo |
| 2 | Broker mínimo (canje y refresh con secret, callbacks de Meta) | Desbloquea TikTok, Meta y LinkedIn |
| 3 | TikTok (con la UX que exige la auditoría) | La auditoría tarda semanas: pedirla apenas la UI esté |
| 4 | Instagram y Facebook (y Threads, con URL temporal) | Business Verification y App Review son lo más lento |
| 5 | LinkedIn (miembros) | Alcance chico sin Community Management |
| — | X | Solo si se decide quién paga los créditos |

La siguiente tarea del roadmap es [`docs/process/02-next/02-publicar-en-redes.md`](../../process/02-next/02-publicar-en-redes.md), con las preguntas que la spec debe cerrar.
