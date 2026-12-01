# Meta: Facebook (Páginas) e Instagram

> Parte de [OAuth de redes sociales](README.md). Investigado el 2026-11-30 en dos rondas. Graph API **v27.0** en los ejemplos vigentes (v26.0 salió el 2026-07-29). Las páginas de Meta no muestran fecha.

**Veredicto**: la red más costosa de integrar. Exige **broker** (el canje lleva el app secret), **verificación del negocio**, **App Review** por permiso con screencast, callbacks HTTPS de borrado de datos, y solo cuentas **profesionales** (Business o Creator) de Instagram. Las cuentas personales de Instagram no tienen API de publicación.

## 1. Dos logins

| | Instagram API with **Instagram Login** | **Facebook Login** (Páginas e Instagram vinculado a una Página) |
| :--- | :--- | :--- |
| Para quién | Cuenta profesional de Instagram, sin Página de Facebook | Páginas de Facebook y cuentas de Instagram conectadas a ellas |
| Authorize | `https://www.instagram.com/oauth/authorize` | `https://www.facebook.com/v27.0/dialog/oauth` |
| Token | `POST https://api.instagram.com/oauth/access_token` con `client_secret` (obligatorio) | `GET https://graph.facebook.com/v27.0/oauth/access_token` con `client_secret` («nunca en el cliente») |
| Token largo (60 días) | `GET https://graph.instagram.com/access_token?grant_type=ig_exchange_token` (con secret) | `grant_type=fb_exchange_token` (con secret); el token de Página derivado de un token largo de usuario no vence |
| Refresh | `GET https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token`: el token debe tener ≥ 24 h y < 60 días; si vence, hay que volver a iniciar sesión | Sin refresh token: renovar el token largo antes de que venza |
| PKCE | No documentado | OIDC con PKCE figura como «en pruebas»; el flujo manual no lo usa |
| Redirect | Coincidencia exacta con «Valid OAuth Redirect URIs»; `localhost`/`127.0.0.1` **no confirmados** (foros: funciona en modo desarrollo) | Ídem; «Enforce HTTPS» por defecto. La guía de escritorio usa un WebView con `https://www.facebook.com/connect/login_success.html`, que RFC 8252 desaconseja |

**Consecuencia**: el redirect debe ser una URL HTTPS del broker (`https://broker/meta/callback`), que canjea el código con el secret y redirige al loopback de la app con un código de un solo uso propio, o la app sondea al broker. Es el patrón «relay» (ver [01](01-arquitectura-escritorio.md) §3.1).

## 2. Permisos por objetivo

| Objetivo | Instagram Login | Facebook Login |
| :--- | :--- | :--- |
| Base | `instagram_business_basic` | `pages_show_list`, `business_management` (si la Página está en un Business Manager) |
| Publicar | `instagram_business_content_publish` | Página: `pages_manage_posts`, `pages_read_engagement`; IG: `instagram_basic`, `instagram_content_publish` |
| Métricas | `instagram_business_manage_insights` | IG: `instagram_manage_insights`; Página: `read_insights`, `pages_read_engagement` |
| Importar | `instagram_business_basic` | `pages_read_user_content` / `instagram_basic` |
| Comentarios | `instagram_business_manage_comments` | IG: `instagram_manage_comments`; Página: `pages_manage_engagement`, `pages_read_user_content` |

Los scopes viejos sin el prefijo `instagram_business_` quedaron obsoletos el 2025-01-27.

## 3. Revisión

| Nivel | Qué permite |
| :--- | :--- |
| Modo desarrollo / Standard Access | Solo cuentas con rol en la app (administrador, desarrollador, tester) |
| **Advanced Access** | Cuentas de cualquier usuario. Exige **Business Verification** y **App Review** de cada permiso |

App Review pide: descripción del caso de uso por permiso, **screencast en inglés** (con subtítulos) del flujo completo, instrucciones y credenciales de prueba para el revisor, ícono de 1024×1024, URL de política de privacidad, **Data Deletion Callback** o instrucciones de borrado, al menos una llamada exitosa de cada permiso, y para Instagram Login solo la plataforma **Web**: hay que darle al revisor un camino web (por ejemplo, una página del broker que muestre el flujo). Tiempos: la comunidad reporta ~20 días y verificaciones de negocio trabadas más de 10 días (abril de 2026). Motivos de rechazo comunes: pedir permisos que el screencast no muestra, screencast sin el login completo, política de privacidad sin cómo borrar datos.

**Data Deletion Callback**: POST con `signed_request` = `<firma>.<payload>` en base64url, HMAC-SHA256 con el app secret; payload con `algorithm`, `issued_at`, `user_id`. Responder `{"url": "<estado>", "confirmation_code": "<código>"}`. Vive en el broker.

## 4. Publicar

### Reels de Instagram

1. `POST /<IG_ID>/media` con `media_type=REELS` y `video_url` (pública: Meta la descarga), `caption`, `cover_url` (JPEG ≤ 8 MB) o `thumb_offset`, `share_to_feed`, `collaborators`, `audio_name`. Para subir desde el disco: `upload_type=resumable` y luego `POST https://rupload.facebook.com/ig-api-upload/v27.0/<CONTAINER_ID>` con `Authorization: OAuth <token>`, `offset` y `file_size` (reanudar con `bytes_transfered`). **La doc dice que la subida reanudable solo está disponible para apps con Facebook Login for Business**: con Instagram Login, el video tiene que estar en una URL pública.
2. Sondear `GET /<CONTAINER_ID>?fields=status_code` (`IN_PROGRESS`, `FINISHED`, `ERROR`, `EXPIRED`) una vez por minuto, hasta 5 minutos. Un contenedor sin publicar en 24 h expira.
3. `POST /<IG_ID>/media_publish` con `creation_id`. Antes de `FINISHED` da el error 9007 (lo reproduce la PoC).
4. Cupo: `GET /<IG_ID>/content_publishing_limit` (100 publicaciones por 24 h móviles; la misma página dice 50 en otra sección).

Límites de Reels: 3 s a 15 min, ≤ 300 MB, MP4 o MOV, H.264 o HEVC, AAC; recomendado 1080×1920 (9:16). Divulgación de IA: `is_ai_generated` (changelog).

### Video en una Página de Facebook

* Subida reanudable: `POST /<APP_ID>/uploads?file_name&file_length&file_type` → `upload:<id>`; `POST /upload:<id>` con la cabecera `file_offset`; `GET /upload:<id>` para reanudar. Luego `POST https://graph-video.facebook.com/v27.0/<PAGE_ID>/videos` con el `file handle`, `title`, `description`, y `published=false` + `scheduled_publish_time` para programar.
* Reels de Página: `POST /<PAGE_ID>/video_reels` con `upload_phase=start|finish` (3 a 90 s, 9:16).
* Token de Página: `GET /me/accounts` con un token de usuario; el que publica necesita la tarea `CREATE_CONTENT`.

## 5. Métricas, importar y comentarios

| Objetivo | Instagram | Página de Facebook |
| :--- | :--- | :--- |
| Métricas | `GET /<MEDIA_ID>/insights?metric=views,reach,likes,comments,shares,saved,total_interactions,ig_reels_avg_watch_time,ig_reels_video_view_total_time`. `impressions` está obsoleta para medios desde el 2024-07-02; `plays` desde v22.0 (abril de 2025, **no verificado** en primaria) | `GET /<VIDEO_ID>/video_insights` (`read_insights`, tarea `ANALYZE`) |
| Importar | `GET /<IG_ID>/media?fields=id,caption,media_type,media_url,permalink,timestamp,thumbnail_url`. `media_url` **se omite** en videos con audio con licencia o con descargas desactivadas | `GET /<PAGE_ID>/videos?fields=source,title,description` (`source` **no verificado**) |
| Comentarios | `GET /<MEDIA_ID>/comments`, `POST /<COMMENT_ID>/replies` (solo de primer nivel), `POST /<COMMENT_ID>?hide=true` | `GET` y `POST /<OBJECT_ID>/comments` (`pages_manage_engagement`) |

## 6. Cuotas

* Sin costo por llamada. *Business Use Case rate limits* por app y cuenta: la cabecera `X-Business-Use-Case-Usage` informa el porcentaje usado; al pasar el 100 % responde el error 80002 (**no verificado** en esta ronda).
* Instagram: 100 publicaciones por API cada 24 h.

## 7. Problemas conocidos

| Problema | Solución |
| :--- | :--- |
| `redirect_uri` «not whitelisted» | Debe coincidir carácter por carácter en el authorize y el canje |
| Token de 1 h que vence | Cambiarlo por el de 60 días y renovarlo antes de que venza |
| 9007 «Media ID is not available» | Publicar antes de `FINISHED`: sondear el estado |
| `media_url` ausente al importar | Audio con licencia; no hay forma de bajarlo por API |
| La revisión no avanza | Business Verification primero; la llamada de prueba necesita el permiso |
| Cuenta personal de Instagram | No tiene API de publicación: pedir al usuario que la pase a profesional (gratis) |
