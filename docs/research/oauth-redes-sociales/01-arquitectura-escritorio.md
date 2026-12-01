# Arquitectura OAuth para una app de escritorio distribuida

> Parte de [OAuth de redes sociales](README.md). Investigado el 2026-11-30. Lo marcado **no verificado** no se confirmó en una fuente primaria.

## 1. Qué fijan los estándares

| Norma | Qué exige para una app nativa | Consecuencia aquí |
| :--- | :--- | :--- |
| [RFC 8252](https://www.rfc-editor.org/rfc/rfc8252) (BCP 212, OAuth for Native Apps) | Navegador del sistema, nunca un WebView embebido (§8.12). Redirect por loopback con IP literal (`127.0.0.1` o `[::1]`), con cualquier puerto (§7.3); el listener vive solo mientras la autorización está pendiente. Un esquema propio debe ser DNS invertido (`com.bypabloc.contentstudio:/oauth`). Un secret embebido no es secreto (§8.4–8.5) | El login se abre con `tauri-plugin-opener` en el navegador del usuario; el callback lo recibe el server Python en un puerto efímero |
| [RFC 7636](https://www.rfc-editor.org/rfc/rfc7636) (PKCE) | `code_verifier` de 43 a 128 caracteres; `code_challenge = BASE64URL(SHA256(verifier))` con `S256` | Verificado con el vector del apéndice B en la PoC (`poc/pkce.py`) |
| [RFC 9700](https://datatracker.ietf.org/doc/html/rfc9700) (BCP 240, OAuth 2.0 Security, enero de 2025) | PKCE obligatorio para clientes públicos; sin flujo implícito ni password; redirect con coincidencia exacta salvo el puerto de loopback; refresh de clientes públicos con **rotación** o ligado al emisor; detectar reuso de un refresh y revocar la familia (§4.14.2) | La PoC modela rotación y reuso; el cliente debe guardar el refresh nuevo de forma atómica |

## 2. Qué admite cada red (resumen)

| Red | PKCE | Sin secret (cliente público) | Loopback `http://127.0.0.1:<puerto>` | ¿Hace falta broker? |
| :--- | :--- | :--- | :--- | :--- |
| YouTube (Google) | Sí, S256 recomendado | Sí: el cliente «Desktop app» es público; `client_secret` opcional | Sí, puerto libre, recomendado para Windows | **No** |
| X | Sí (S256 o plain) | Sí, «Native App» = cliente público | Coincidencia exacta con los callbacks registrados; loopback **no verificado** | No, salvo que X no acepte loopback |
| TikTok | Obligatorio en escritorio (su doc pide el hash en **hex**) | **No**: canje, refresh y revoke exigen `client_secret` | Sí: `localhost` o `127.0.0.1` con puerto o `*` (Login Kit for Desktop) | **Sí** |
| Meta (Facebook, Instagram) | Facebook Login con OIDC + PKCE figura «en pruebas»; el flujo manual exige secret | **No**: el canje del código y el token de 60 días exigen el app secret | No confirmado; la guía de escritorio usa `login_success.html` en un WebView | **Sí** (además, Meta pide un callback HTTPS de borrado de datos) |
| Threads | No documentado | **No**: el canje exige `client_secret` | No confirmado | **Sí**; y el video se publica desde una URL pública |
| LinkedIn | Solo para apps nativas aprobadas | En general, no | No verificado | **Sí** |

Detalle y fuentes en cada archivo de plataforma.

## 3. Arquitectura propuesta

```text
Client (Tauri)                Server local (127.0.0.1:41830)                 Broker HTTPS (solo si la red exige secret)
  «Conectar YouTube»  ──POST /accounts/youtube/connect──▶  genera verifier+state, abre listener efímero
  abre el navegador   ◀──── authorize_url ──────────────
  (navegador del sistema) ── login en la red ──▶ redirect a http://127.0.0.1:<efímero>/callback?code&state
                                                 valida state, canje del code
                                                   ├─ red pública (Google, X): POST /token directo con code_verifier
                                                   └─ red con secret (Meta, Threads, LinkedIn, TikTok):
                                                        POST https://broker/<red>/token {code, verifier, redirect} ──▶ agrega client_secret
                                                 guarda tokens cifrados (DPAPI) y avisa por SSE
```

| Pieza | Decisión recomendada | Motivo |
| :--- | :--- | :--- |
| Quién abre el listener | El server Python (ya vive en loopback y es dueño de los trabajos de subida) | El token lo usan los trabajos de la cola, no la ventana; así la publicación programada funciona sin la ventana abierta |
| Navegador | El del sistema (`tauri-plugin-opener`, ya fijado en el stack) | RFC 8252 §8.12; Google bloquea los WebView embebidos |
| Puerto del callback | Efímero (`('127.0.0.1', 0)`) para Google; **fijo registrado** para las redes que exigen coincidencia exacta (Meta, X, LinkedIn) | La PoC prueba el efímero; un puerto fijo puede estar ocupado: tener 2 o 3 registrados de respaldo |
| Esquema `content-studio://` | No para OAuth | Ya existe (spec 031) pero no es DNS invertido y casi ninguna red lo acepta para escritorio |
| Broker | Un servicio mínimo sin estado (Cloudflare Worker o similar) que solo agrega el secret al canje y al refresh, y recibe los callbacks de borrado de Meta | Es la única pieza en la nube; va como decisión de stack (`stack.md` §5) y con ficha en `docs/process/WARNING/` |
| Tokens en disco | DPAPI (`CryptProtectData`) y el blob en la base local; o el Administrador de credenciales si cabe en 2560 bytes | Medido en la PoC: 2561 bytes falla con el error 1783 |
| Refresh | Un lock por cuenta; escribir el par nuevo antes de usar el access | X, TikTok y Threads rotan; dos workers que refrescan a la vez pierden la sesión |
| Programación | Local cuando la red no la ofrece (TikTok, X, Threads, LinkedIn); `publishAt` en YouTube y `scheduled_publish_time` en Páginas de Facebook | El equipo debe estar encendido a la hora; avisarlo en la UI |

### 3.1 El broker en detalle

* **Sin estado y sin tokens guardados**: recibe `{code, code_verifier, redirect_uri}` o `{refresh_token}`, agrega `client_id` y `client_secret`, reenvía a la red y devuelve la respuesta. No registra los tokens.
* **Abuso**: cualquiera que copie el binario puede llamar al broker. Mitigación: limitar por IP, aceptar solo los `redirect_uri` registrados, y comprobar que el `code` es de un solo uso (la red ya lo hace). Un atacante solo obtiene tokens de cuentas que él mismo autorizó.
* **Lo que Meta exige además**: URL de política de privacidad, URL de *Data Deletion Callback* (POST con `signed_request` HMAC-SHA256 firmado con el app secret; responde `{url, confirmation_code}`) y *Deauthorize Callback*. Ambas necesitan el secret, así que viven en el broker.
* **Alternativa sin broker**: «trae tu propia app» (BYO): cada usuario crea su app y pega su `client_id`/`secret`. Sirve para uso personal, pero **X lo prohíbe** explícitamente («requerir que los usuarios finales registren sus propias apps») y Meta, TikTok y LinkedIn no la aprobarían para un producto. No sirve para el instalador público.

## 4. Almacenamiento de tokens en Windows

| Opción | Límite | Medido aquí |
| :--- | :--- | :--- |
| Administrador de credenciales (`CredWriteW`, `CRED_TYPE_GENERIC`) | Blob de 2560 bytes (`CRED_MAX_CREDENTIAL_BLOB_SIZE = 5 × 512`) | 912 bytes OK; 2561 bytes → error 1783 (`RPC_X_BAD_STUB_DATA`) |
| DPAPI (`CryptProtectData`, alcance del usuario) | Sin tope práctico | 20 000 bytes cifrados y descifrados |
| `keyring` de Python (`WinVaultKeyring`) | Usa CredWrite: mismo tope | No se agrega: sería una dependencia nueva para 40 líneas de `ctypes` |
| `keyring` crate / `tauri-plugin-stronghold` | — | No aplica: el dueño de los tokens es el server Python |

Recomendación: tabla `social_accounts` en la base con el JSON de tokens cifrado con DPAPI, y `expires_at` en claro para planificar el refresh. Al desconectar: revocar en la red (si tiene endpoint) y borrar la fila.

## 5. Librerías

| Librería | Uso | Veredicto |
| :--- | :--- | :--- |
| stdlib (`http.server`, `urllib`, `hashlib`, `secrets`, `ctypes`) | Loopback, PKCE, canje, subidas y DPAPI | Alcanza: la PoC completa no usa dependencias |
| `httpx` (ya está con FastAPI) | Subidas con streaming y timeouts | Sí, para el código del producto |
| Authlib, requests-oauthlib | Clientes OAuth genéricos | No hacen falta: cada red se aparta del estándar en algo (PKCE hex de TikTok, tokens de 60 días de Meta) |
| `google-api-python-client` + `google-auth-oauthlib` | SDK oficial de YouTube con `InstalledAppFlow.run_local_server()` | Útil como referencia; arrastra muchas dependencias |
| [tauri-plugin-oauth](https://github.com/FabianLars/tauri-plugin-oauth) | Listener localhost desde Rust | No: el listener va en el server |

## 6. Cómo lo resuelven otros

| Proyecto | Modelo | Lección |
| :--- | :--- | :--- |
| [Postiz](https://github.com/gitroomhq/postiz-app) (AGPL-3.0) | App web autoalojada: cada instalación registra sus propias apps en cada red | El autoalojado obliga a BYO app; no copiar su código (AGPL) |
| Mixpost | Igual: BYO app por instalación | Mismo modelo |
| OBS / Streamlabs | Login de YouTube y Twitch desde escritorio con su propia app verificada | La app verificada del proyecto es la que se distribuye |
| Ayrshare, Upload-Post (agregadores) | Una API paga para todas las redes; ellos pasaron las auditorías | Cobro por perfil (Ayrshare: desde ~149 USD/mes, **no verificado**), el video y los tokens pasan por un tercero; contradice «sin APIs pagas en la nube» |
| Buffer API | API REST legada sin apps nuevas desde 2019; se retira el 2027-02-01 | No sirve |
