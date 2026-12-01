# Spec 045: contexto y decisión

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../process/WARNING/README.md) (ficha `045-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-045/` o `tmp/spec-045/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Precondición

La 044 está en `origin/dev` (`783427ac`, PR #142).

## 2. Hallazgos

- Primer login real (2026-12-01): el callback mostraba `<p>Listo: puedes cerrar esta pestaña…</p>` sin estilo (`api/routes/llm_chatgpt.py`, `start_login`).
- `oauth.Listener` respondía la misma página aunque `complete` fallara: un `state` distinto o `access_denied` también decían «Listo».
- El ID token de OpenAI para apps no trae el plan: `https://api.openai.com/auth` solo tiene `per_user_salt`, y el access token lleva `encrypted_auth_metadata`. Por eso `plan` queda en `null` y la tarjeta mostraba «· plan » vacío.
- Las seis tareas con `chatgpt` terminaron con la cuenta real: 44 s en total.

## 3. Solución

- **D-1**: `llm/chatgpt/page.py` arma un HTML autocontenido (sin red ni fuentes externas) con los colores, el radio y las familias tipográficas de `tokens.css`, en claro y en oscuro según `prefers-color-scheme`. Se descarta servir el bundle del client: el listener es un `http.server` de un solo uso.
- **D-2**: `Listener` recibe `respond(query) -> html`; `login.start` canjea y elige la página de éxito o la de error con el código. Se descarta redirigir a una ruta del server: el listener se cierra tras el callback.
- **D-3**: con `plan` vacío, `llm.chatgpt.signed_in_no_plan`. Se descarta leer el plan por otra API: la preview no lo expone.

## 4. Fuera de alcance

- Cerrar la pestaña sola: los navegadores no dejan que una página cierre una pestaña que no abrió un script.
- Quitarle «Experimental» al proveedor.

## 5. Criterios de aceptación

- **AC-1**: WHEN el canje sale bien THEN el navegador recibe una página con «Content Studio», el título «Sesión iniciada con ChatGPT», el texto para volver a la app, `lang` del idioma de la app y estilos para claro y oscuro.
- **AC-2**: WHEN el canje falla (`state` distinto, `access_denied`, ID token inválido) THEN la página dice «No se completó el inicio de sesión» con el código escapado, y nunca «Sesión iniciada».
- **AC-3**: WHEN la cuenta tiene sesión sin plan THEN la tarjeta dice «Sesión iniciada como {email}» sin «· plan».

## 6. Debe sonar / no debe sonar

No aplica.
