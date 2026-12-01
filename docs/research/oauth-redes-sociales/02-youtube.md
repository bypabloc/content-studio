# YouTube (Google OAuth 2.0 + YouTube Data API v3 + Analytics)

> Parte de [OAuth de redes sociales](README.md). Investigado el 2026-11-30 en dos rondas (la segunda leyó las páginas primarias). Las páginas de Google no muestran fecha de actualización.

**Veredicto**: la red más fácil. Cliente público «Desktop app» con PKCE y loopback, **sin broker**. El cuello de botella es la cuota (por proyecto, compartida por todos los usuarios del instalador) y la verificación de la pantalla de consentimiento.

## 1. OAuth

| Punto | Dato | Fuente |
| :--- | :--- | :--- |
| Authorize | `GET https://accounts.google.com/o/oauth2/v2/auth` | [installed-apps](https://developers.google.com/youtube/v3/guides/auth/installed-apps) |
| Token y refresh | `POST https://oauth2.googleapis.com/token` (`grant_type=authorization_code` o `refresh_token`) | Ídem |
| Revocar | `POST https://oauth2.googleapis.com/revoke?token=…` | Ídem |
| PKCE | «Always use PKCE»; usar `S256` (si se omite el método, vale `plain`) | Ídem |
| Secret | «Desktop apps are public clients»; `client_secret` opcional. La consola entrega uno igual: no es secreto y puede ir en el binario | Ídem |
| Redirect | `http://127.0.0.1:<puerto>` o `http://[::1]:<puerto>`, cualquier puerto; OOB (copiar y pegar) ya no existe; esquema propio no para escritorio | Ídem |
| Access token | `expires_in` en la respuesta (en la práctica ~3600 s; la doc no fija el valor) | [oauth2](https://developers.google.com/identity/protocols/oauth2) |
| Refresh token | Siempre se emite a apps instaladas; con la app en estado **Testing** vence a los **7 días** | Ídem (confirmado) |
| Refresh tokens por cuenta y cliente | Hay un tope: al pasarlo, el más viejo se invalida sin aviso (50 o 100 según terceros, **no verificado**) | Ídem |
| Rotación | No documentada: Google devuelve el mismo refresh | — |

Parámetros útiles: `access_type=offline` (convención de la doc web), `prompt=consent` para forzar un refresh nuevo, `include_granted_scopes=true` para pedir scopes de a poco, `login_hint`.

## 2. Scopes por objetivo

| Objetivo | Scope | Nota |
| :--- | :--- | :--- |
| Publicar (video, miniatura, programar) | `https://www.googleapis.com/auth/youtube.upload` | Miniatura y `videos.update` necesitan `youtube` o `youtube.force-ssl` |
| Métricas | `https://www.googleapis.com/auth/yt-analytics.readonly` (+ `youtube.readonly`) | `yt-analytics-monetary.readonly` solo si hay ingresos |
| Importar (listar videos, bajar subtítulos) | `youtube.readonly` y `youtube.force-ssl` (captions) | **No hay API para bajar el archivo de video** (ver §4) |
| Comentarios | `https://www.googleapis.com/auth/youtube.force-ssl` | Leer, responder, moderar |

Todos los scopes de YouTube que no son de solo identidad se tratan como **sensibles** en la verificación (la página de scopes no publica la clasificación por scope; **no verificado** si alguno es restringido y exige CASA). Pedir los scopes de a poco (`include_granted_scopes`) por función: conectar solo con `youtube.upload` y sumar el resto al activar métricas o comentarios.

## 3. Verificación y auditoría

| Paso | Qué es | Plazo |
| :--- | :--- | :--- |
| Pantalla de consentimiento en **Testing** | Hasta un tope de usuarios de prueba (100 según la consola, la doc no da cifra), pantalla «app no verificada», refresh de 7 días | Inmediato |
| **Verificación de marca** | Nombre, logo, dominio verificado en Search Console, página de inicio y política de privacidad en ese dominio | Días |
| **Verificación de scopes sensibles** | Justificación por scope y **video demo** (no listado en YouTube) que muestre la pantalla de consentimiento con el `client_id` y el uso de cada scope | «Hasta 10 días» |
| **Auditoría de cumplimiento de YouTube API Services** (formulario «Audit and Quota Extension») | Revisión de que la app cumple los [Términos](https://developers.google.com/youtube/terms/api-services-terms-of-service) y las [Políticas para desarrolladores](https://developers.google.com/youtube/terms/developer-policies); obligatoria para pedir más cuota | Sin plazo oficial; la comunidad reporta de 1 a 8 semanas |

**Videos privados**: la página de `videos.insert` dice hoy: «Videos uploaded from unverified API projects are **not** restricted to private viewing mode». La regla de 2020 (todo privado hasta la auditoría) aparece en issues viejos ([porjo/youtubeuploader#86](https://github.com/porjo/youtubeuploader/issues/86)); hay que confirmarlo con una subida real con un proyecto nuevo.

Requisitos de los Términos que afectan a la UI (confirmados): enlace a los Términos de YouTube en la pantalla de subida (§9.1), enlace a la política de privacidad de Google y una política propia publicada (§4 y §7), y borrar los datos de la API al terminar (§24.3). Las políticas para desarrolladores agregan (según la comunidad, **no verificado** en esta ronda): permitir revocar desde la app y no guardar métricas más de 30 días sin refrescarlas.

## 4. Endpoints por objetivo

| Objetivo | Llamada | Cuota |
| :--- | :--- | :--- |
| Subir | `POST https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status` con el JSON de metadatos y `X-Upload-Content-Length`/`X-Upload-Content-Type`; responde `Location` (URI de sesión). Luego `PUT` por trozos múltiplos de 256 KiB con `Content-Range`; `308 Resume Incomplete` con `Range`; ante un 5xx, `PUT` vacío con `Content-Range: bytes */<total>` para saber qué llegó | Bucket propio: **100 subidas por día** por proyecto (1 unidad cada una) |
| Metadatos | `snippet.title` (≤ 100), `description` (≤ 5000 bytes), `tags`, `categoryId`, `defaultLanguage`; `status.privacyStatus`, `status.publishAt` (exige `private`), `status.selfDeclaredMadeForKids`, `status.containsSyntheticMedia` (divulgación de contenido alterado o sintético) | — |
| Miniatura | `POST https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId=…`; JPEG o PNG, ≤ 50 MB en la API; el canal debe estar verificado (teléfono) para miniaturas propias | 50 |
| Shorts | Sin flag: vertical o cuadrado y ≤ 3 min. Agregar `#Shorts` al título no es obligatorio | — |
| Límites | 256 GB o 12 h; > 15 min exige canal verificado | — |
| Métricas | `GET https://youtubeanalytics.googleapis.com/v2/reports?ids=channel==MINE&metrics=views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,likes,subscribersGained&dimensions=day&filters=video==<id>&startDate=…&endDate=…` | Aparte de la Data API |
| Métricas masivas | Reporting API (`jobs` y reportes diarios en CSV) | — |
| Listar propios | `channels.list?mine=true&part=contentDetails` → playlist `uploads` → `playlistItems.list` → `videos.list` (`fileDetails` y `processingDetails` solo para el dueño) | 1 por llamada |
| Subtítulos | `captions.list` (50), `captions.download` (200), `captions.insert` (400) | — |
| Comentarios | `commentThreads.list?videoId=…` (1), `comments.insert` con `parentId` para responder (50), `comments.setModerationStatus` (50) | — |

**Importar el video**: la Data API no permite descargar el archivo. Las alternativas son Google Takeout (manual) o yt-dlp, que viola los Términos de YouTube si se integra en la app; **no se recomienda**. «Importar» queda en metadatos, métricas y subtítulos.

## 5. Cuota

* 10 000 unidades por día y proyecto, más los buckets propios de `videos.insert` (100/día) y `search.list` (100/día). Se reinicia a medianoche del Pacífico.
* Es **por proyecto**: con un instalador público, todos los usuarios comparten esas 100 subidas diarias. La auditoría es la única vía para ampliarla.
* Costo económico: ninguno.

## 6. Ejemplo mínimo (HTTP)

```text
GET https://accounts.google.com/o/oauth2/v2/auth?client_id=<id>&redirect_uri=http://127.0.0.1:53111&response_type=code
    &scope=https://www.googleapis.com/auth/youtube.upload&code_challenge=<S256>&code_challenge_method=S256&state=<rnd>
POST https://oauth2.googleapis.com/token   code, code_verifier, client_id, redirect_uri, grant_type=authorization_code
POST https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status
     Authorization: Bearer <access>   X-Upload-Content-Length: <n>   X-Upload-Content-Type: video/mp4
     {"snippet":{"title":"…","description":"…","tags":["…"]},"status":{"privacyStatus":"private","publishAt":"2026-12-05T15:00:00Z"}}
  → 200  Location: <sesión>
PUT <sesión>   Content-Range: bytes 0-8388607/<n>   → 308  Range: bytes=0-8388607
PUT <sesión>   Content-Range: bytes 8388608-…/<n>   → 201 {"id":"<videoId>"}
```

La PoC (`poc/uploads.py`, función `resumable`) reproduce este protocolo con un 503 inyectado y la reanudación.

Referencias de código: [google-api-python-client, upload_video.py](https://github.com/youtube/api-samples/blob/master/python/upload_video.py) (`MediaFileUpload(resumable=True)` y `next_chunk()` con reintentos), `google_auth_oauthlib.flow.InstalledAppFlow.run_local_server(port=0)` (loopback efímero).

## 7. Problemas conocidos

| Problema | Solución |
| :--- | :--- |
| `invalid_grant` a los 7 días | La app sigue en Testing: publicarla (In production) o verificarla |
| `quotaExceeded` con pocos usuarios | Cuota compartida del proyecto: auditoría o limitar subidas por usuario |
| `uploadLimitExceeded` | Límite diario del **canal** (distinto de la cuota) |
| Videos bloqueados en privado (proyectos viejos) | Los ya bloqueados no se desbloquean al auditar |
| `invalidPublishAt` | `publishAt` exige `privacyStatus=private` y una fecha futura |
| `thumbnails.set` 403 | Canal sin verificar por teléfono |
