# Spec 043: elegir el proveedor del asistente por tarea en la app

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `043-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-043/` o `tmp/spec-043/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

| Campo | Valor |
| :--- | :--- |
| Tipo | feature |
| Escala | Medium (6–10 archivos) |
| Rama | `feature/043-proveedores-ui` desde `origin/dev`, en `../content-studio-worktrees/043-proveedores-ui/` |
| Depende de | `042-proveedores-server` (comprobada en la Precondición de 01) |
| Origen | Pedido del usuario (2026-12-01) · [`docs/research/suscripciones-ia/`](../../../research/suscripciones-ia/README.md) |

## Objetivo

Que el usuario elija en Ajustes > Asistente qué proveedor responde cada grupo de tareas (guion, música, subtítulos y publicar), vea si cada CLI está instalado y con sesión, elija su modelo, y que los botones de IA funcionen con el proveedor de su tarea.

## Cuándo leer cada archivo

| Archivo | Qué trae | Cuándo leer |
| :--- | :--- | :--- |
| [01-contexto-y-decision.md](01-contexto-y-decision.md) | Hallazgos, D-n, fuera de alcance y AC | Primero |
| [02-diseno.md](02-diseno.md) | API, pantallas, estados y textos | Antes de la primera fase |
| [fases/1-api/](fases/1-api/plan-tdd.md) | `GET /llm/providers` | Fase 1 |
| [fases/2-ajustes-y-botones/](fases/2-ajustes-y-botones/plan-tdd.md) | Ajustes por tarea, tarjetas de proveedor y botones de IA | Fase 2 |
| [03-verificacion-final.md](03-verificacion-final.md) | Batería, e2e y `app-check` | Con los commits hechos |

## Estado por fase

| Fase | Qué | Ciclos | AC | Commit | Estado |
| :--- | :--- | :--- | :--- | :--- | :--- |
| F1 | [API](fases/1-api/plan-tdd.md) | C1 | AC-1 | 54b1871 | IMP |
| F2 | [Ajustes y botones](fases/2-ajustes-y-botones/plan-tdd.md) | C2, C3, C4 | AC-2, AC-3, AC-4, AC-5 | 016d7c2 | IMP |
| FV | [Verificación final](03-verificacion-final.md) | - | todos | este cierre | IMP |

## Decisiones cerradas (no reabrir)

1. **D-1**: `GET /llm/providers` devuelve `registry.status_all`; `?refresh=true` salta la caché (agente).
2. **D-2**: Ajustes > Asistente gana una sección «Proveedor por tarea» con cuatro selectores que guardan `llm.provider.<grupo>` por `/settings` (usuario: «por tarea»).
3. **D-3**: una tarjeta por proveedor de suscripción con su estado, el selector de modelo (`llm.model.<proveedor>`), el comando para iniciar sesión y «Volver a comprobar»; Codex con el aviso de uso personal (usuario, 2026-12-01).
4. **D-4**: `AssistantButton` recibe el grupo; está listo si su proveedor lo está (`local`: runtime y modelo; CLI: instalado y `logged_in` distinto de `false`); si no, enlaza a Ajustes > Asistente con el motivo (agente).
5. **D-5**: el login de los CLIs no se hace desde la app: se muestra el comando y un botón para copiarlo (agente; investigación §3.2).

## Reglas críticas

- Solo lo que piden los AC; nada de «Fuera de alcance».
- Componentes del catálogo (`ui-components.md`); `ui-structure` sin excepciones.
- Textos en los tres catálogos; nombres de proveedor y de modelo con `i18n-ignore` donde sean nombres propios.
- El correo de las cuentas no aparece en ninguna pantalla de esta spec.
- Sin Computer Use: la UI se verifica con e2e y `python -m devtools app-check run`.

## Matriz de verificación

| AC | Fase | Ciclo | Test | Verificación real |
| :--- | :--- | :--- | :--- | :--- |
| AC-1 | F1 | C1 | `server/tests/unit/src/content_studio/api/routes/test_llm.py::test_ac1_*` | `curl /llm/providers` con `studio serve` |
| AC-2 | F2 | C2 | `client/tests/unit/src/features/assistant/AssistantSettings.test.tsx::AC-2` | e2e `happy-assistant-providers` |
| AC-3 | F2 | C3 | `client/tests/unit/src/features/assistant/ProviderCard.test.tsx::AC-3` | e2e y `app-check` |
| AC-4 | F2 | C4 | `client/tests/unit/src/features/assistant/AssistantButton.test.tsx::AC-4` | e2e `neg-assistant-provider-logged-out` |
| AC-5 | F2 | C2, C3 | e2e de 03 §1 | `app-check` en claro y oscuro |

## WARNING y PENDING

- WARNING: ninguna prevista.
- PENDING: `043-contraste-y-plural.md`.
