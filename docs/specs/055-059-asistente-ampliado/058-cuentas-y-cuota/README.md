# Spec 058-cuentas-y-cuota: cuota visible y varias cuentas de ChatGPT

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `NN-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-NN/` o `tmp/spec-NN/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

| Campo | Valor |
| :--- | :--- |
| Tipo | feature |
| Escala | Medium (6–10 archivos) |
| Rama | `feature/058-cuentas-y-cuota` desde `origin/dev`, en `../content-studio-worktrees/058-cuentas-y-cuota/` |
| Depende de | 055 |
| Origen | Pedido del usuario (lote 055–059) |

## Objetivo

Ajustes > Asistente dice cuánto queda de la ventana de uso de Claude, Codex y ChatGPT, y la tarjeta de ChatGPT guarda varias cuentas y deja elegir la activa.

## Cuándo leer cada archivo

| Archivo | Qué trae | Cuándo leer |
| :--- | :--- | :--- |
| [01-contexto-y-decision.md](01-contexto-y-decision.md) | Hallazgos, D-n, AC | Primero |
| [fases/1-cuota/](fases/1-cuota/plan-tdd.md) | Cuota por proveedor | Fase 1 |
| [fases/2-cuentas/](fases/2-cuentas/plan-tdd.md) | Varias cuentas de ChatGPT | Fase 2 |
| [03-verificacion-final.md](03-verificacion-final.md) | Corridas reales | Al final |

## Estado por fase

| Fase | Qué | Ciclos | AC | Commit | Estado |
| :--- | :--- | :--- | :--- | :--- | :--- |
| F1 | [cuota](fases/1-cuota/plan-tdd.md) | C1–C3 | AC-1, AC-2, AC-3 | 09120cb0 | IMP |
| F2 | [cuentas](fases/2-cuentas/plan-tdd.md) | C4–C5 | AC-4, AC-5 | 4d0db02a | IMP |
| FV | [Verificación final](03-verificacion-final.md) | - | todos | cierre | IMP |

## Decisiones cerradas (no reabrir)

1. **D-1**: Codex informa la cuota en `status` con `account/rateLimits/read` del `app-server` que ya se lanza (agente, 2026-12-02).
2. **D-2**: Claude pasa a `--output-format stream-json --verbose` y guarda el último `rate_limit_event` en `llm.quota.claude` (agente).
3. **D-3**: ChatGPT guarda en `llm.quota.chatgpt` cuándo se agotó la cuota (no hay otro dato en la preview) (agente).
4. **D-4**: varias cuentas = la activa en `secret.chatgpt.account` y las demás en `secret.chatgpt.saved`, cifradas con DPAPI; una cuenta para todas las tareas (responde la pregunta de `02-next/04`) (agente).

## Reglas críticas

- Ningún token sale por la API ni por `/settings`; la cuota no lleva datos personales.
- Textos en los tres catálogos.

## Matriz de verificación

| AC | Fase | Ciclo | Test | Verificación real |
| :--- | :--- | :--- | :--- | :--- |
| AC-1 | F1 | C1 | `server/tests/unit/src/content_studio/llm/providers/test_codex.py::test_ac1_*` | `studio llm providers --refresh` |
| AC-2 | F1 | C2 | `test_claude.py::test_ac2_*` | una tarea real con Claude |
| AC-3 | F1 | C3 | `test_chatgpt.py::test_ac3_*`, e2e `happy-quota` | app-check |
| AC-4 | F2 | C4 | `server/tests/unit/src/content_studio/llm/chatgpt/test_store.py::test_ac4_*` | login real de una segunda cuenta (si el usuario la tiene) |
| AC-5 | F2 | C5 | `tests/e2e/settings/happy-chatgpt-accounts.e2e.ts` | app-check |

## WARNING y PENDING

- WARNING: `058-cuentas-y-cuota.md`.
- PENDING: `058-segunda-cuenta-real.md` si no se pudo iniciar sesión con una segunda cuenta.
