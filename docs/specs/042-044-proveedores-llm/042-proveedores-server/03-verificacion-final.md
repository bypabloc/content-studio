# Spec 042: verificación final

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `042-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-042/` o `tmp/spec-042/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

Una sola vez, con los tres commits hechos y antes del push. Si algo falla, se corrige con commits `fix: …` y se repite solo lo rojo.

## 1. Batería

| # | Comando | Aplica si |
| :--- | :--- | :--- |
| 1 | `uv run ruff check && uv run ruff format --check` | siempre |
| 2 | `python -m devtools test-runner --type=all` | siempre |
| 7 | `uv run studio llm --help`, `uv run studio llm providers`, un caso real y uno de error (`--provider nope`); `| cat` no pregunta nada | toca el CLI |

## 2. Comprobaciones propias

Con las sesiones de este equipo (Claude Max, ChatGPT Plus por Codex, Google por Antigravity). Las salidas van a `out/llm/` como cualquier trabajo; los textos de prueba, en `tmp/spec-042/`.

1. `uv run studio llm providers --refresh` → los cuatro con `installed: true`; `claude` y `codex` con `logged_in: true`; ningún correo en la salida [AC-6].
2. `uv run studio llm script-review --provider claude --file tmp/spec-042/guion.txt`, igual con `codex` y `agy` → exit 0 y JSON válido; `params.json` con `provider` [AC-3, AC-4, AC-5, AC-9].
3. `uv run studio llm music-caption --provider claude "lofi tranquilo con lluvia"`, igual con `codex` y `agy` [AC-10].
4. Las tres de subtítulos y `publish` con cada proveedor, encoladas por la API (`POST /jobs` con `studio serve`) sobre un proyecto creado en `tmp/spec-042/` → `done` y `result.json` válido; durante las de suscripción, `python -m devtools gpu-turn status` dice libre [AC-7, AC-10].
5. Con `CLAUDE_CONFIG_DIR` apuntando a una carpeta vacía, `script-review --provider claude` → exit 1 y `error.llm_not_logged_in` en menos de 5 s [AC-3].
6. Las mismas tareas con `--provider local` (toma el candado solo) → el comportamiento de hoy [AC-1, AC-7].

Tiempo por tarea y proveedor en una tabla del PR.

## 3. Escucha

No aplica.

## 4. Cierre, PR y merge

- [ ] Toda decisión con su ficha en `WARNING/` y todo pendiente en `PENDING/`.
- [ ] `docs/process/01-done/llm.md`: «Qué hace hoy» (proveedores), «Dónde vive» (`llm/providers/`) e Historial.
- [ ] Spec de lote: deja sus fases en `IMP`; la carpeta del lote la borra la 044.
- [ ] `git fetch origin dev` y merge de `origin/dev` si avanzó; un solo push.
- [ ] `gh pr list --head feature/042-proveedores-llm`; si no existe, `gh pr create --base dev` con problema, solución, cómo probar, la tabla de tiempos y las fichas.
- [ ] `gh pr checks <n> --watch`; con todo verde, `gh pr merge <n> --merge`.
- [ ] Desde el principal: `git fetch origin dev` y `python -m devtools worktree close 042-proveedores-llm`.
