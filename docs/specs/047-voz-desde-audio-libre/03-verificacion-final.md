# Spec 047: verificación final

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../process/WARNING/README.md) (ficha `047-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-047/` o `tmp/spec-047/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Batería

| # | Comando |
| :--- | :--- |
| 1 | `uv run ruff check && uv run ruff format --check` |
| 2 | `python -m devtools test-runner --type=all` |
| 3 | `python -m devtools test-runner --type=e2e` |
| 4 | Corrida real (§2) con la cola (`studio serve` o la API), que toma el candado sola |

## 2. Comprobaciones propias

1. Crear el perfil `spec-047` y transcribir un audio con habla libre (una narración de `out/narration/`) con `transcribe` → `GET /voices/import/suggest` devuelve tramos de 8 a 12 s [AC-4, AC-5].
2. Importar el primer tramo → `takes/<estilo>/1.txt` con lo oído y `check.json` sin `text` [AC-2].
3. Elegirla → `<estilo>.txt` igual a `1.txt` [AC-1].
4. Narrar con Qwen3-TTS 1.7B y la voz `spec-047` con `--evaluate` → WER bajo 0,15, duración y LUFS medidos.
5. Borrar el perfil `spec-047` al terminar (va a la papelera del perfil).

## 3. Escucha

La ruta de la narración de §2.4 va en el PR.

## 4. Cierre, PR y merge

- [ ] Ficha `docs/process/01-done/voices.md` actualizada.
- [ ] `git rm -r docs/specs/047-voz-desde-audio-libre/` y su fila del índice.
- [ ] Un push, PR a `dev`, checks, merge y `worktree close`.
