# Spec 042: proveedores del asistente en el server (local, Claude, Codex y Antigravity)

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `042-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-042/` o `tmp/spec-042/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

| Campo | Valor |
| :--- | :--- |
| Tipo | feature |
| Escala | Large (11+ archivos) |
| Rama | `feature/042-proveedores-llm` desde `origin/dev`, en `../content-studio-worktrees/042-proveedores-llm/` |
| Depende de | ninguna (lote [042-044](../README.md), primera spec) |
| Origen | Pedido del usuario (2026-12-01) · [`docs/research/suscripciones-ia/`](../../../research/suscripciones-ia/README.md) |

## Objetivo

Que cada tarea del asistente (revisar guion, describir música, subtítulos y publicar) pueda correr con la suscripción del usuario a través del CLI oficial que ya instaló y con el que inició sesión (Claude Code, Codex o Antigravity), además del modelo local de hoy, sin que la app toque sus credenciales.

## Cuándo leer cada archivo

| Archivo | Qué trae | Cuándo leer |
| :--- | :--- | :--- |
| [01-contexto-y-decision.md](01-contexto-y-decision.md) | Hallazgos de las PoC, decisiones D-n, fuera de alcance, AC | Primero |
| [02-diseno.md](02-diseno.md) | Flujo, CLI, datos, diseño por módulo y textos | Antes de la primera fase |
| [fases/1-nucleo/](fases/1-nucleo/plan-tdd.md) | Transporte común y runner de CLIs | Fase 1 |
| [fases/2-proveedores/](fases/2-proveedores/plan-tdd.md) | Claude, Codex, Antigravity y el registro con su estado | Fase 2 |
| [fases/3-cola-y-cli/](fases/3-cola-y-cli/plan-tdd.md) | Selección por tarea, recurso de la cola, `task_main` y `studio llm` | Fase 3 |
| [03-verificacion-final.md](03-verificacion-final.md) | Batería y corridas reales con cada proveedor | Con todos los commits hechos |

## Estado por fase

| Fase | Qué | Ciclos | AC | Commit | Estado |
| :--- | :--- | :--- | :--- | :--- | :--- |
| F1 | [Núcleo](fases/1-nucleo/plan-tdd.md) | C1, C2 | AC-1, AC-2 | 1c86684 | IMP |
| F2 | [Proveedores](fases/2-proveedores/plan-tdd.md) | C3, C4, C5, C6 | AC-3, AC-4, AC-5, AC-6 | fa45b86 | IMP |
| F3 | [Cola y CLI](fases/3-cola-y-cli/plan-tdd.md) | C7, C8 | AC-7, AC-8, AC-9 | 90ba187 | IMP |
| FV | [Verificación final](03-verificacion-final.md) | - | todos, AC-10 | fix leer estado claude | IMP |

## Decisiones cerradas (no reabrir)

1. **D-1**: un proveedor es un transporte `send(messages, rule, model) -> str`; el JSON, la validación y el reintento con el error quedan en `client.ask`, comunes a todos (agente, 2026-12-01).
2. **D-2**: Factory Method con `PROVIDERS` en `llm/providers/registry.py`: `local`, `claude`, `codex`, `agy` (la 044 suma `chatgpt`) (agente).
3. **D-3**: solo los CLIs oficiales sin modificar; la app nunca lee, copia ni guarda sus credenciales; el login lo hace el usuario en cada CLI (investigación §3.2, §4.2; usuario, 2026-12-01).
4. **D-4**: cada pedido corre aislado: carpeta temporal vacía, entorno sin variables de Claude Code, prompt por stdin y las banderas medidas en las PoC; nunca `--bare` (agente, PoC).
5. **D-5**: Codex por `codex exec` por pedido (el `.exe` nativo, no el `.cmd` de npm); `app-server` solo para listar modelos (agente, PoC).
6. **D-6**: OpenAI recibe `schema.strict(rule)`; la validación propia sigue con el `rule` original (agente, PoC `codex.output_schema_task`).
7. **D-7**: `local` sigue en el recurso `gpu` con `LlmWarm`; los proveedores de suscripción van al recurso `cpu` y no toman el candado (agente).
8. **D-8**: proveedor por grupo de tareas (`script`, `music`, `subtitles`, `publish`) en `llm.provider.<grupo>`; modelo por proveedor en `llm.model.<proveedor>`; ambos quedan en `params.json` (usuario: «por tarea», 2026-12-01).
9. **D-9**: errores nuevos `llm_provider_missing`, `llm_not_logged_in`, `llm_quota_exceeded` y `llm_provider_failed`, con texto en los tres catálogos (agente).
10. **D-10**: Codex lleva `personal_use_only` en el registro: la UI (043) muestra el aviso de uso personal (usuario, 2026-12-01).

## Reglas críticas

- Solo lo que piden los AC; nada de «Fuera de alcance».
- Nunca leer `~/.claude`, `~/.codex`, `~/.gemini` ni ningún archivo de credenciales; nunca `--bare`.
- Nunca texto del usuario por argv: siempre stdin (el `.cmd` de npm pasa por cmd.exe y argv tiene tope de 32 767 caracteres).
- Los tests no lanzan los CLIs reales: usan ejecutables falsos (`server/tests/.../fake_cli.py`); las corridas reales van en la verificación final.
- Cada `.py` de fuente en 300 líneas o menos; tests en 800. Solo stdlib en el nivel superior de `llm/`.
- Textos visibles en los tres catálogos `messages/{es,en,pt}.json`; identificadores en inglés.
- `local` no cambia de comportamiento: sus tests actuales siguen verdes sin tocarlos.

## Matriz de verificación

| AC | Fase | Ciclo | Test | Verificación real |
| :--- | :--- | :--- | :--- | :--- |
| AC-1 | F1 | C1 | `server/tests/unit/src/content_studio/llm/test_client.py::test_ac1_*` | solo pytest |
| AC-2 | F1 | C2 | `server/tests/unit/src/content_studio/llm/providers/test_cli.py::test_ac2_*` | solo pytest |
| AC-3 | F2 | C3 | `.../llm/providers/test_claude.py::test_ac3_*` | `studio llm script-review --provider claude` |
| AC-4 | F2 | C4 | `.../llm/providers/test_codex.py::test_ac4_*`, `.../llm/test_schema.py::test_ac4_strict_*` | `--provider codex` |
| AC-5 | F2 | C5 | `.../llm/providers/test_agy.py::test_ac5_*` | `--provider agy` |
| AC-6 | F2 | C6 | `.../llm/providers/test_registry.py::test_ac6_*` | `studio llm providers` |
| AC-7 | F3 | C7 | `.../services/test_llm_task.py::test_ac7_*`, `.../jobs/test_llm_warm.py::test_ac7_*` | un trabajo en la cola con `gpu-turn status` libre |
| AC-8 | F3 | C7 | `.../services/test_llm_task.py::test_ac8_*` | `params.json` del trabajo real |
| AC-9 | F3 | C8 | `.../cli/test_llm.py::test_ac9_*` | `studio llm providers` y un error |
| AC-10 | FV | - | - | Las seis tareas con cada proveedor (03 §2) |

## WARNING y PENDING

- WARNING: `042-proveedores-suscripcion.md` (uso de los CLIs con la suscripción y sus términos; se repasa antes de pasar a `main`).
- PENDING: ninguna prevista.
