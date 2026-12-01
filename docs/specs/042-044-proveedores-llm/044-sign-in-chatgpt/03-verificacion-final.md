# Spec 044: verificación final e integral del lote

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `044-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-044/` o `tmp/spec-044/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

Una sola vez, con los tres commits hechos y antes del push. Es la verificación integral del lote 042–044.

## 1. Batería

| # | Comando | Aplica si |
| :--- | :--- | :--- |
| 1 | `uv run ruff check && uv run ruff format --check` | siempre |
| 2 | `python -m devtools test-runner --type=all` | siempre |
| 7 | `uv run studio llm providers --refresh` | toca el CLI |
| 8 | `python -m devtools test-runner --type=e2e` | toca el client |

## 2. Comprobaciones propias

1. **Login real** (lo hace el usuario): con la app, Ajustes > Asistente > «Continue with ChatGPT», iniciar sesión con la cuenta Plus y aprobar el uso del plan: `signed_in` con plan [AC-2, AC-6]. Si el usuario no está, se actualiza `PENDING/suscripciones-siwc-login.md` con los pasos de la app y se sigue con el resto.
2. Con la sesión: `uv run python docs/research/suscripciones-ia/poc/run_all.py siwc` sin escenarios saltados, y la tabla de `02-pruebas-de-concepto.md` completada [AC-5].
3. **Integral**: las seis tareas (`script_review`, `music_caption`, `subtitles_translate`, `subtitles_correct`, `subtitles_keywords`, `publish`) con `local`, `claude`, `codex`, `agy` y `chatgpt` sobre el mismo guion, la misma descripción y el mismo proyecto de subtítulos en `tmp/spec-044/`: todas `done` y `result.json` válido; tabla de tiempos por tarea y proveedor en el PR [AC-8].
4. El registro no es legible en la base: el valor de `secret.chatgpt.account` no contiene `eyJ` [AC-3].
5. `python -m devtools app-check run` con un escenario que abre Ajustes > Asistente en claro y oscuro; capturas a `image-reader` [AC-7].

## 3. Escucha

No aplica.

## 4. Cierre, PR y merge

- [ ] `WARNING/044-sign-in-chatgpt-experimental.md` con su fila; `PENDING/suscripciones-siwc-login.md` cerrada (si el login real pasó) o actualizada.
- [ ] `docs/process/01-done/llm.md`: los cinco proveedores, «Dónde vive» e Historial; `docs/research/suscripciones-ia/02-pruebas-de-concepto.md` con los escenarios de SIWC.
- [ ] Última spec del lote: `git rm -r docs/specs/042-044-proveedores-llm/` y las tres filas de `docs/specs/README.md`.
- [ ] `git fetch origin dev` y merge de `origin/dev` si avanzó; un solo push.
- [ ] `gh pr create --base dev` si no existe; `gh pr checks <n> --watch`; `gh pr merge <n> --merge`.
- [ ] Desde el principal: `python -m devtools worktree close 044-sign-in-chatgpt`.
