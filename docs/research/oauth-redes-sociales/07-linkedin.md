# LinkedIn (Share on LinkedIn, Community Management API)

> Parte de [OAuth de redes sociales](README.md). Investigado el 2026-11-30 en dos rondas. Versión de la API por la cabecera `Linkedin-Version: YYYYMM` (mensual; cada versión vive ~1 año: 202601 se retira el 2027-01-15).

**Veredicto**: publicar en el perfil del miembro es accesible con el producto **Share on LinkedIn** (`w_member_social`). Métricas de posts de miembros existen (`r_member_postAnalytics`), pero **leer comentarios** de miembros es restringido, y todo lo de **páginas de empresa** pasa por Community Management API, que solo se aprueba a **organizaciones legales registradas con uso comercial**. Canje con `client_secret` y redirect **HTTPS**: hace falta **broker**.

## 1. OAuth

| Punto | Dato |
| :--- | :--- |
| Authorize | `GET https://www.linkedin.com/oauth/v2/authorization` (`response_type=code`, `client_id`, `redirect_uri`, `state`, `scope` con espacios) |
| Token | `POST https://www.linkedin.com/oauth/v2/accessToken` con `client_secret` (**Required: Yes**) |
| Redirect | «Add the redirect (callback) URL via HTTPS»; loopback **no confirmado** |
| PKCE | Solo para apps nativas aprobadas ([authorization-code-flow-native](https://learn.microsoft.com/en-us/linkedin/shared/authentication/authorization-code-flow-native)); no para el resto |
| Vida | Access 60 días; refresh programático (365 días) solo para socios aprobados: el resto debe volver a autorizar cada 60 días |
| Revoke | `POST https://www.linkedin.com/oauth/v2/revoke` (**no verificado** en esta ronda) |

## 2. Productos y permisos

| Objetivo | Miembro (perfil personal) | Organización (página) |
| :--- | :--- | :--- |
| Producto | Share on LinkedIn (+ Sign In with LinkedIn using OpenID Connect) | Community Management API (Development y Standard tier) |
| Publicar | `w_member_social` | `w_organization_social` |
| Métricas | `r_member_postAnalytics` (`GET /rest/memberCreatorPostAnalytics?q=entity`) | `r_organization_social`, `rw_organization_admin` (`organizationalEntityShareStatistics`) |
| Importar | `r_member_social` (**restringido**) | `r_organization_social` |
| Comentarios | Leer: `r_member_social_feed` (**restringido**, «granted to select developers only»); escribir: `w_member_social_feed` | `r_organization_social_feed`, `w_organization_social_feed` |

Community Management: email y organización verificados, sitio web y política de privacidad, un super admin de la página verifica la app, nada de marcas de LinkedIn en la app. Development tier: 500 llamadas por app y 100 por miembro al día, por 12 meses (**no verificado**). Standard tier: formulario y **screencast** del OAuth, publicar, ver un comentario y los datos del comentarista que se muestran. Si se rechaza, se crea otra app.

## 3. Publicar video

1. `POST https://api.linkedin.com/rest/videos?action=initializeUpload` con `{"initializeUploadRequest": {"owner": "urn:li:person:<id>", "fileSizeBytes": <n>, "uploadCaptions": false, "uploadThumbnail": true}}` → `uploadInstructions[]` (`firstByte`, `lastByte`, `uploadUrl`), `uploadToken`, `video` (URN).
2. `PUT <uploadUrl>` por cada parte de 4 MiB (`application/octet-stream`); guardar la cabecera `etag`.
3. `POST /rest/videos?action=finalizeUpload` con `video`, `uploadToken` y `uploadedPartIds` (los ETag en orden).
4. `GET /rest/videos/<urn>` hasta `AVAILABLE`.
5. `POST https://api.linkedin.com/rest/posts` con `{"author": "urn:li:person:<id>", "commentary": "…", "visibility": "PUBLIC", "distribution": {"feedDistribution": "MAIN_FEED"}, "content": {"media": {"id": "urn:li:video:<id>", "title": "…"}}, "lifecycleState": "PUBLISHED"}` → 201 con `x-restli-id`.

Cabeceras: `Linkedin-Version: 202611`, `X-Restli-Protocol-Version: 2.0.0`. Límites: ≤ 5 GB en `initializeUpload`; 3 s a 30 min y MP4 según la tabla de especificaciones (que es de anuncios). Subtítulos SRT con `uploadCaptions`. Sin programación nativa.

## 4. Problemas conocidos

| Problema | Solución |
| :--- | :--- |
| `invalid_grant` a los 60 días | Sin refresh programático: pedir de nuevo el login (avisar antes de que venza) |
| 403 por versión | `Linkedin-Version` retirada: actualizar cada pocos meses |
| Community Management rechazado | Hace falta una organización legal; un particular no entra |
