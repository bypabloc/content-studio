# Threads (Meta)

> Parte de [OAuth de redes sociales](README.md). Investigado el 2026-11-30 en dos rondas. Dominio: `graph.threads.net` o `graph.threads.com` (los dos valen según la referencia).

**Veredicto**: API propia, separada de Instagram, con app de Meta y App Review. Exige **broker** (el canje lleva `client_secret`) y el video se publica **desde una URL pública**: no hay subida desde el disco documentada. Para un instalador local eso significa alojar el archivo temporalmente (en el broker o un bucket con URL firmada y vida corta).

## 1. OAuth

| Punto | Dato |
| :--- | :--- |
| Authorize | `https://threads.net/oauth/authorize` (`client_id`, `redirect_uri`, `scope` separado por comas, `response_type=code`, `state`) |
| Token | `POST https://graph.threads.net/oauth/access_token` con `client_secret` (obligatorio); el código vale 1 h y un solo uso |
| Token largo | `GET https://graph.threads.net/access_token?grant_type=th_exchange_token&client_secret=…` → 60 días |
| Refresh | `GET https://graph.threads.net/refresh_access_token?grant_type=th_refresh_token` (token largo con ≥ 24 h); si pasan 60 días sin refrescar, vence |
| PKCE | No documentado |
| Redirect | Coincidencia exacta con las URIs registradas; loopback **no verificado** |

## 2. Permisos

| Objetivo | Permiso |
| :--- | :--- |
| Base | `threads_basic` (obligatorio) |
| Publicar | `threads_content_publish` |
| Métricas | `threads_manage_insights` |
| Importar | `threads_basic` (`GET /me/threads`) |
| Comentarios (respuestas) | `threads_read_replies`, `threads_manage_replies` |

Sin Advanced Access (App Review) solo funcionan las cuentas con rol en la app.

## 3. Publicar video

1. `POST /<USER_ID>/threads?media_type=VIDEO&video_url=<URL pública>&text=…` (también `alt_text`, `topic_tag`, `reply_control`, `is_made_with_ai`).
2. `GET /<CONTAINER_ID>?fields=status` hasta `FINISHED` (`IN_PROGRESS`, `ERROR`, `EXPIRED`).
3. `POST /<USER_ID>/threads_publish?creation_id=<CONTAINER_ID>`.

Cupo: 250 publicaciones por 24 h (**no verificado** en primaria; consultar `GET /<USER_ID>/threads_publishing_limit`). Límites de video: 5 min y 1 GB según terceros, **contradictorios y no verificados**. El mismo flujo de contenedor que Instagram: lo reproduce la PoC (`uploads.container`).

## 4. Métricas, importar y respuestas

| Objetivo | Llamada |
| :--- | :--- |
| Métricas por post | `GET /<MEDIA_ID>/insights?metric=views,likes,replies,reposts,quotes,shares` (datos desde el 2024-06-01) |
| Métricas de la cuenta | `GET /<USER_ID>/threads_insights` (suma `clicks`, `followers_count`, `follower_demographics`) |
| Importar | `GET /<USER_ID>/threads?fields=id,text,media_type,media_url,permalink,timestamp` |
| Leer respuestas | `GET /<MEDIA_ID>/replies` y `/conversation` (**no confirmados** en la segunda ronda); `GET /<MEDIA_ID>/pending_replies` si el post aprueba respuestas |
| Responder | Crear un contenedor con `reply_to_id=<MEDIA_ID>` y publicarlo (**no confirmado** en primaria) |
| Ocultar | `POST /<REPLY_ID>/manage_reply?hide=true` (solo de primer nivel) |

## 5. Problemas conocidos

| Problema | Solución |
| :--- | :--- |
| Canje que falla | `redirect_uri` idéntico y `client_secret` correcto |
| Video que no se publica | `video_url` inaccesible o el contenedor no terminó |
| Revisión rechazada por un screencast de Instagram | El screencast debe mostrar Threads |
