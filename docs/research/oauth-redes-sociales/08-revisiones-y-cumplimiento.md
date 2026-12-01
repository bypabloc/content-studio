# Revisiones, auditorías y requisitos comunes

> Parte de [OAuth de redes sociales](README.md). Lo que hay que tener **antes** de pedir cada revisión para un instalador público.

## 1. Lo que piden todas

| Requisito | YouTube | Meta (FB, IG, Threads) | TikTok | X | LinkedIn |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Dominio propio verificado | Sí (Search Console) | Sí (para Business Verification) | Solo para `PULL_FROM_URL` | No | Sí (sitio de la organización) |
| Sitio web que describa la app | Sí | Sí | Sí (motivo de rechazo frecuente) | Caso de uso en el portal | Sí |
| Política de privacidad pública | Sí, con el enlace a la de Google | Sí, con cómo borrar datos | Sí | Sí | Sí |
| Términos de servicio | Recomendado | Recomendado | Sí | — | — |
| Video demo / screencast | Sí (no listado en YouTube) | Uno por permiso, en inglés con subtítulos | Sí, con la UX de §3 de [05](05-tiktok.md) | No | Standard tier |
| Entidad legal / negocio verificado | No | **Business Verification** para Advanced Access | No | No | **Organización legal** para Community Management |
| Callback de borrado de datos | No | **Sí** (o instrucciones) | No | No | No |
| Plazo típico | 10 días (scopes) + semanas (auditoría de cuota) | ~3 semanas y más | ~3 semanas con rechazos | Inmediato (pago) | Semanas |

## 2. Qué debe hacer la app (todas)

* Mostrar qué cuenta está conectada y permitir **desconectarla** (revocar en la red y borrar los tokens locales).
* Pedir solo los scopes de la función que se activa, y explicar cada uno.
* Borrar los datos de la red cuando el usuario desconecta o lo pide; no guardar métricas viejas sin refrescarlas (YouTube).
* Mostrar los enlaces que exige cada red en la pantalla de publicación: Términos de YouTube; Music Usage Confirmation de TikTok.
* Respetar la elección del usuario: nada de privacidad por defecto en TikTok, nada de publicar sin una acción explícita.
* Divulgación de contenido generado por IA: `containsSyntheticMedia` (YouTube), `is_aigc` (TikTok), `is_ai_generated` (Instagram), `is_made_with_ai` (Threads). content-studio narra con voces clonadas y genera música: **marcarlo siempre**.

## 3. Datos del usuario y el broker

* El broker no guarda tokens ni videos; solo agrega el secret y reenvía. Para Threads (y Reels con Instagram Login), el video necesita una URL pública temporal: un bucket con URL firmada de vida corta, borrado al publicar.
* La política de privacidad debe decir qué pasa por el broker y qué no.
* Eso es un servicio en la nube: decisión de stack (`stack.md` §5) con su ficha en `docs/process/WARNING/`.
