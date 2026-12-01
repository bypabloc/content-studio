# Spec 043: verificación final

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `043-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-043/` o `tmp/spec-043/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Batería

| # | Comando | Aplica si |
| :--- | :--- | :--- |
| 1 | `uv run ruff check && uv run ruff format --check` | siempre |
| 2 | `python -m devtools test-runner --type=all` | siempre |
| 8 | `python -m devtools test-runner --type=e2e` | toca el client |

## 2. Comprobaciones propias

1. `python -m devtools app-check run --scenario=smoke` → Ajustes en claro y oscuro con la sección nueva; capturas a `image-reader` [AC-5].
2. Un escenario `tests/e2e/app-check/043-assistant-providers.check.ts` con `--data=temp` sobre el server real: elegir Claude para «Revisar el guion», volver a Narración y correr «Revisar con IA» con un guion corto → aparece el diff [AC-2, AC-4].
3. `curl -H "Authorization: Bearer <token>" http://127.0.0.1:41830/llm/providers?refresh=true` → estado real, sin correo [AC-1].

## 3. Escucha

No aplica.

## 4. Cierre, PR y merge

- [ ] `docs/process/01-done/llm.md`: UI de proveedores e Historial.
- [ ] Spec de lote: fases en `IMP`; la carpeta la borra la 044.
- [ ] `git fetch origin dev` y merge de `origin/dev` si avanzó; un solo push.
- [ ] `gh pr create --base dev` si no existe; `gh pr checks <n> --watch`; `gh pr merge <n> --merge`.
- [ ] Desde el principal: `python -m devtools worktree close 043-proveedores-ui`.
