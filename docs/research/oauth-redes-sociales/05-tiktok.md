# TikTok (Login Kit for Desktop + Content Posting API + Display API)

> Parte de [OAuth de redes sociales](README.md). Investigado el 2026-11-30 en dos rondas. Las páginas de TikTok tienen fechas del 25 al 30 de noviembre de 2026.

**Veredicto**: Login Kit tiene un modo **escritorio** con loopback, pero el canje, el refresh y el revoke **exigen `client_secret`**: hace falta **broker**. Sin **auditoría**, todo lo publicado queda en `SELF_ONLY` (privado), solo con cuentas privadas y como máximo 5 usuarios por día. **No hay API pública de comentarios** para creadores.

## 1. OAuth

| Punto | Dato | Fuente |
| :--- | :--- | :--- |
| Authorize | `https://www.tiktok.com/v2/auth/authorize/` con `client_key`, `scope` (comas), `redirect_uri`, `state`, `response_type=code`, `code_challenge`, `code_challenge_method=S256` | [login-kit-desktop](https://developers.tiktok.com/doc/login-kit-desktop) |
| PKCE | Obligatorio en escritorio. **«You must use hex encoding of SHA256»**: el desafío es el SHA-256 en hexadecimal, no base64url como RFC 7636 | Ídem (cita) |
| Redirect | Solo `http(s)://localhost` o `127.0.0.1`, con puerto fijo o `*` (`http://127.0.0.1:*/callback/`); máx. 10 URIs; sin parámetros dinámicos | Ídem |
| Token | `POST https://open.tiktokapis.com/v2/oauth/token/` con `client_key`, **`client_secret`**, `code`, `grant_type=authorization_code`, `redirect_uri`, `code_verifier` | [oauth-get-a-user-access-token](https://developers.tiktok.com/doc/oauth-get-a-user-access-token) |
| Refresh | Mismo endpoint, `grant_type=refresh_token` con `client_secret`. **Rota**: «Refresh tokens are rotated»; el viejo deja de servir | [oauth-refresh-a-user-access-token](https://developers.tiktok.com/doc/oauth-refresh-a-user-access-token) |
| Revoke | `POST https://open.tiktokapis.com/v2/oauth/revoke/` (`client_key`, `client_secret`, `token`) | [oauth-revoke-a-user-access-token](https://developers.tiktok.com/doc/oauth-revoke-a-user-access-token) |
| Vida | Texto: access 2 h (24 h en el ejemplo, `expires_in: 86400`), refresh 180 días (365 en el ejemplo). Leer siempre `expires_in` y `refresh_expires_in` | Ídem |

La PoC implementa las dos variantes del desafío (`pkce.challenge` y `pkce.challenge_hex`).

## 2. Scopes

| Objetivo | Scope |
| :--- | :--- |
| Identidad | `user.info.basic` (y `user.info.profile`, `user.info.stats` para seguidores y likes) |
| Publicar directo | `video.publish` |
| Subir a la bandeja (borrador que el usuario termina en la app) | `video.upload` |
| Métricas e importar | `video.list` |
| Comentarios | **No existe** fuera de la Research API (que es para investigadores, no aplica) |

## 3. Auditoría y requisitos de UX

* Cliente sin auditar: todo sale en `SELF_ONLY`; si la cuenta es pública, `init` falla con `unaudited_client_can_only_post_to_private_accounts`; como máximo 5 usuarios publicando por 24 h.
* Con auditoría: cupo de creadores activos según la estimación del formulario; `reached_active_user_cap` al pasarlo.
* Plazo: sin cifra oficial; casos de 2026 reportan ~3 semanas con uno o dos rechazos ([genfeed#10734](https://github.com/genfeedai/genfeed.ai/issues/10734)).
* **Requisitos de UX** ([content-sharing-guidelines](https://developers.tiktok.com/doc/content-sharing-guidelines)), que el auditor revisa en el video demo:
  * Llamar a `creator_info/query` al abrir la pantalla de publicación y mostrar el apodo de la cuenta.
  * `privacy_level` elegido por el usuario entre `privacy_level_options`, **sin valor por defecto**.
  * Comentarios, dúo y stitch desmarcados por defecto y deshabilitados si `creator_info` lo indica.
  * Divulgación de contenido de marca (`brand_content_toggle`, `brand_organic_toggle`) y la declaración «Al publicar, aceptas la Music Usage Confirmation de TikTok».
  * Vista previa y título editable; sin marcas de agua ni texto promocional agregados por la app; avisar que el procesamiento puede tardar unos minutos.
  * Respetar `max_video_post_duration_sec`.
* Motivos de rechazo comunes: sitio o política de privacidad incompletos, la UI no cumple lo anterior, scopes pedidos que la demo no usa, app con aspecto de demo interna.

## 4. Publicar

1. `POST https://open.tiktokapis.com/v2/post/publish/creator_info/query/` → `creator_nickname`, `privacy_level_options`, `comment_disabled`, `duet_disabled`, `stitch_disabled`, `max_video_post_duration_sec`.
2. `POST /v2/post/publish/video/init/` (directo) o `/v2/post/publish/inbox/video/init/` (bandeja) con:
   ```json
   {"post_info": {"title": "Texto con #hashtags", "privacy_level": "PUBLIC_TO_EVERYONE", "disable_comment": false,
                  "video_cover_timestamp_ms": 1000, "is_aigc": true},
    "source_info": {"source": "FILE_UPLOAD", "video_size": 52428800, "chunk_size": 10485760, "total_chunk_count": 5}}
   ```
   → `publish_id` y `upload_url` (vale 1 h).
3. `PUT <upload_url>` por trozos en orden con `Content-Range: bytes <a>-<b>/<total>` y `Content-Type: video/mp4` → 206 intermedio, 201 al final.
4. `POST /v2/post/publish/status/fetch/` con `publish_id` hasta `PUBLISH_COMPLETE` o `FAILED`.

Reglas de trozos ([media-transfer-guide](https://developers.tiktok.com/doc/content-posting-api-media-transfer-guide)): de 5 a 64 MB; el último hasta 128 MB (absorbe el resto); menos de 5 MB va en uno; de 1 a 1000 trozos; `total_chunk_count = floor(video_size / chunk_size)`. Lo calcula `uploads.tiktok_chunks` de la PoC, con doctests.

Video: MP4 (recomendado), WebM o MOV; H.264 (recomendado), H.265, VP8, VP9; 23 a 60 FPS; 360 a 4096 px por lado; ≤ 4 GB; hasta 10 min por API (el tope real del creador lo da `creator_info`). `PULL_FROM_URL` exige un dominio verificado por DNS. Miniatura: solo `video_cover_timestamp_ms` (un cuadro del video). **No hay programación**: se programa localmente.

## 5. Métricas e importar

* `POST https://open.tiktokapis.com/v2/video/list/?fields=id,title,create_time,cover_image_url,share_url,duration,view_count,like_count,comment_count,share_count` con `{"max_count": 20, "cursor": <ms>}` → `videos`, `cursor`, `has_more`. Solo videos **públicos**.
* `POST /v2/video/query/` con `filters.video_ids` (hasta 20) para refrescar métricas de videos conocidos.
* **Ningún campo da la URL del archivo**: «importar» se limita a metadatos, portada y métricas.

## 6. Cuotas

| Límite | Valor |
| :--- | :--- |
| `video/init` | 6 por minuto por token |
| `video/list`, `video/query`, `user/info` | 600 por minuto (ventana deslizante) |
| Publicaciones por cuenta | ~15 por día, compartidas entre todos los clientes (`spam_risk_too_many_posts`) |
| Costo | Ninguno |

## 7. Problemas conocidos

| Problema | Solución |
| :--- | :--- |
| El refresh falla tras el primer uso | Rotación: guardar el refresh nuevo antes de usar el access |
| Todo sale privado | Falta la auditoría; avisarlo en la UI |
| `invalid_request` en el canje | Desafío en base64url en vez de hex, o `redirect_uri` distinto al registrado |
| Trozos rechazados | Tamaño fuera de 5–64 MB o desorden |
