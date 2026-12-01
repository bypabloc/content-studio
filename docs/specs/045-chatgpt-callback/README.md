# Spec 045: página del callback de ChatGPT con el estilo de la app

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../process/WARNING/README.md) (ficha `045-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-045/` o `tmp/spec-045/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

| Campo | Valor |
| :--- | :--- |
| Tipo | feature |
| Escala | Small (4 archivos de código) |
| Rama | `feature/045-chatgpt-callback` desde `origin/dev`, en `../content-studio-worktrees/045-chatgpt-callback/` |
| Depende de | 044 (en `dev`, PR #142) |
| Origen | Pedido del usuario (2026-12-01), tras el primer login real |

## Objetivo

La pestaña a la que vuelve el navegador tras «Continue with ChatGPT» es una página con la identidad de Content Studio que dice si el inicio de sesión salió bien o no. La tarjeta de Ajustes deja de mostrar «· plan » vacío.

## Cuándo leer cada archivo

| Archivo | Qué trae | Cuándo leer |
| :--- | :--- | :--- |
| [01-contexto-y-decision.md](01-contexto-y-decision.md) | Hallazgos, decisiones, fuera de alcance y AC | Primero |
| [fases/1-pagina/](fases/1-pagina/plan-tdd.md) | Ciclos TDD, archivos y commit | Al implementar |
| [03-verificacion-final.md](03-verificacion-final.md) | Batería, capturas y cierre | Con el commit hecho |

## Estado por fase

| Fase | Qué | Ciclos | AC | Commit | Estado |
| :--- | :--- | :--- | :--- | :--- | :--- |
| F1 | [Página y tarjeta](fases/1-pagina/plan-tdd.md) | C1, C2, C3 | AC-1, AC-2, AC-3 | - | PEN |
| FV | [Verificación final](03-verificacion-final.md) | - | todos | - | PEN |

## Decisiones cerradas (no reabrir)

1. **D-1**: HTML autocontenido generado por el server con los tokens de `client/src/styles/tokens.css` copiados (usuario, 2026-12-01).
2. **D-2**: la página depende del resultado del canje: éxito o error con su código.
3. **D-3**: sin plan en los claims, la tarjeta dice solo «Sesión iniciada como {email}».

## Reglas críticas

- Solo lo que piden los AC; nada de «Fuera de alcance».
- Cada `.py` de fuente en 300 líneas o menos; tests en 800.
- Textos visibles en los tres catálogos `messages/{es,en,pt}.json`; el código de error se escapa en el HTML.

## Matriz de verificación

| AC | Fase | Ciclo | Test | Verificación real |
| :--- | :--- | :--- | :--- | :--- |
| AC-1 | F1 | C1 | `server/tests/unit/src/content_studio/llm/chatgpt/test_page.py::test_ac1_success_page` | Captura claro y oscuro con `image-reader` |
| AC-2 | F1 | C2 | `test_oauth.py::test_ac2_login_rejections`, `test_page.py::test_ac2_error_page_escapes_the_code` | Captura de la página de error |
| AC-3 | F1 | C3 | `ChatgptCard.test.tsx` «AC-3: sin plan muestra solo la cuenta» | Ajustes con la sesión real |

## WARNING y PENDING

- WARNING: ninguna.
- PENDING: cierra `suscripciones-siwc-login.md` (el login real pasó el 2026-12-01).
