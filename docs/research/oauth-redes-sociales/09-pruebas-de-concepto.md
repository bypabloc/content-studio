# Pruebas de concepto

> Parte de [OAuth de redes sociales](README.md). Sin credenciales (decisión del usuario, 2026-11-30): un proveedor simulado reproduce las reglas documentadas de cada red, y el almacenamiento de tokens se prueba de verdad en Windows.

## Cómo correrlas

```bash
uv run python docs/research/oauth-redes-sociales/poc/run_all.py        # 17 escenarios; exit 1 si alguno falla
cd docs/research/oauth-redes-sociales/poc && uv run python -m doctest pkce.py mock_provider.py uploads.py
```

El reporte queda en `tmp/oauth-poc/report.json`. Solo stdlib: no hace falta red ni dependencias.

| Archivo | Qué es |
| :--- | :--- |
| [`poc/pkce.py`](poc/pkce.py) | Verificador, desafío S256 (vector del apéndice B de RFC 7636) y la variante en hex de TikTok |
| [`poc/mock_provider.py`](poc/mock_provider.py) | Proveedor simulado: `/authorize`, `/token` con PKCE, rotación y reuso; subida reanudable de YouTube; contenedor de Instagram y Threads; subida por partes de X; un 429 |
| [`poc/loopback.py`](poc/loopback.py) | Cliente de escritorio: listener efímero en `127.0.0.1:0`, `state`, canje y refresh |
| [`poc/uploads.py`](poc/uploads.py) | Clientes de subida: `resumable` (YouTube), `x_chunked` (X), `container` (Instagram y Threads) y `tiktok_chunks` (plan de trozos) |
| [`poc/token_store.py`](poc/token_store.py) | Administrador de credenciales (`CredWriteW`/`CredReadW`/`CredDeleteW`) y DPAPI con `ctypes` |
| [`poc/run_all.py`](poc/run_all.py) | Los escenarios |

## Resultado (2026-11-30, Windows 11, Python 3.15.2)

| Escenario | Resultado |
| :--- | :--- |
| `pkce_vector_rfc7636` | PASS |
| `authorize_loopback_pkce` | PASS |
| `redirect_ajeno_rechazado` | PASS |
| `refresh_rota` | PASS |
| `refresh_viejo_revoca_familia` | PASS |
| `familia_revocada_pide_login` | PASS |
| `youtube_reanudable` | PASS |
| `youtube_reanuda_tras_503` | PASS |
| `x_initialize_append_finalize` | PASS |
| `instagram_contenedor` | PASS |
| `tiktok_plan_de_chunks` | PASS |
| `retry_after_429` | PASS |
| `credman_guarda` | PASS |
| `credman_lee` | PASS |
| `credman_borra` | PASS |
| `credman_tope_2560` | PASS |
| `dpapi_ida_y_vuelta` | PASS |

## Qué demuestran

| Escenario | Hallazgo para la implementación |
| :--- | :--- |
| `authorize_loopback_pkce` | El flujo completo de RFC 8252 cabe en ~100 líneas de stdlib: listener de un solo uso en un puerto que elige el sistema, `state` aleatorio y canje con `code_verifier` |
| `redirect_ajeno_rechazado` | El proveedor compara esquema, host y ruta pero no el puerto (RFC 8252 §7.3). Las redes que exigen coincidencia exacta (Meta, X, LinkedIn) necesitan un puerto **fijo** registrado |
| `refresh_rota`, `refresh_viejo_revoca_familia`, `familia_revocada_pide_login` | Con rotación (X, TikTok), usar un refresh viejo revoca toda la sesión: el cliente debe guardar el par nuevo **antes** de usar el access y serializar los refresh por cuenta |
| `youtube_reanudable`, `youtube_reanuda_tras_503` | Tras un 5xx, `PUT` vacío con `Content-Range: bytes */<total>` devuelve lo recibido (`Range`) y se sigue desde ahí. Trozos múltiplos de 256 KiB |
| `x_initialize_append_finalize` | `finalize` no es el final: hay que sondear `STATUS` hasta `succeeded` antes de `POST /2/tweets` |
| `instagram_contenedor` | Publicar antes de `FINISHED` da el error 9007; el sondeo es obligatorio |
| `tiktok_plan_de_chunks` | 3 MB → 1 trozo; 25 MB → 2 de 10 MB (el último absorbe 15 MB); los doctests fijan las reglas de 5/64/128 MB |
| `retry_after_429` | Respetar `Retry-After` en vez de reintentar a ciegas |
| `credman_*` | El Administrador de credenciales guarda, lee y borra; **2561 bytes fallan con el error 1783**: un JSON con varios tokens largos puede no caber |
| `dpapi_ida_y_vuelta` | DPAPI cifra 20 000 bytes sin problema: es la opción para guardar el JSON de tokens en la base |

Un hallazgo de la propia PoC: en Windows, un `http.server` que responde sin leer el cuerpo de la petición cierra el socket con datos pendientes y el cliente recibe `WinError 10053` (RST). El server del producto (uvicorn) no tiene el problema, pero un listener de loopback hecho a mano debe vaciar el cuerpo.

## Qué no prueban (queda para la primera spec, con credenciales reales)

* Que Google entregue el refresh sin `client_secret` con un cliente «Desktop app» real, y la regla de privacidad de videos de proyectos no verificados.
* Que X y Meta acepten `http://127.0.0.1:<puerto>` como callback.
* El formato real del desafío PKCE de TikTok (hex o base64url).
* Tamaños reales de los tokens de cada red (para elegir entre Credential Manager y DPAPI).
