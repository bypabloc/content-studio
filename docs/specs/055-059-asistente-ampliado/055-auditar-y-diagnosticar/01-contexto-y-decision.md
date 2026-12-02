# Spec 055: contexto y decisión

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `NN-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-NN/` o `tmp/spec-NN/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Precondición

No aplica (sale de `origin/dev` en 14f655fc).

## 2. Contexto

El asistente tiene seis tareas (`llm/task_main.py`, `TASKS`), todas de una vuelta: un prompt, una respuesta JSON validada y una propuesta que el usuario acepta. Ninguna opina sobre el guion entero (`script_review` corrige párrafos) y, cuando un trabajo falla, la cola solo muestra «Error» y el botón de reintentar.

### Términos

| Término | Significado | En el código |
| :--- | :--- | :--- |
| Tarea | Un trabajo `llm.<tarea>` con `validate`, `run` y opcionalmente `prepare` y `finish` | `llm/tasks/`, `TASKS` |
| Grupo | Conjunto de tareas que comparten proveedor en Ajustes | `providers/registry.GROUPS` |
| Log del trabajo | stdout y stderr del proceso | `logs/jobs/<id>.log` (`jobs/runner.py`) |

### Hallazgos de la exploración

- **Una tarea nueva solo pide un módulo y una línea en `TASKS`**: `services/llm_task.service` arma validación, recurso y comando; `SERVICES` incluye `llm.<tarea>` por cada una (`services/registry.py`).
- **`prepare(conn, params)` puede completar los params desde la base**: lo hace `publish.prepare` con la transcripción (`llm/tasks/publish.py`).
- **El log de cada trabajo está en `paths.LOGS / 'jobs' / f'{id}.log'`** (`jobs/runner.py`) y el error en `jobs.error_code` y `error_detail` (`db/jobs.py`).
- **La duración estimada ya existe**: `script_lint.estimate_seconds(text, style)`.
- **`GROUPS` mapea cada tarea a su grupo** y `resolve` lee `llm.provider.<grupo>` (`providers/registry.py`); el client lista los grupos en `TASK_GROUPS` (`features/assistant/useAssistant.ts`).

## 3. Solución

- `llm/tasks/script_audit.py` y `llm/tasks/job_diagnose.py` con sus prompts; una línea en `TASKS` y en `GROUPS` por cada una.
- Grupo `general` en el server y el client.
- UI: `ScriptAudit` junto a «Revisar con IA» y `JobDiagnosis` desde la fila con error.

- **D-1: auditar es una tarea aparte, sin reescribir** — mezclarla con `script_review` cambiaría su contrato (diff por párrafo). Se descarta pedir la duración al modelo porque el código ya la calcula mejor.
- **D-2: el contexto del diagnóstico se arma en `prepare`** — así queda en `params.json` y el trabajo es reproducible. Se descarta mandar el log entero: los CLIs tienen tope de entrada y el final del log es lo que dice el error.
- **D-3: grupo `general`** — el diagnóstico no es de ninguna sección; se descarta reusar `script` porque el usuario no podría elegir otro proveedor.
- **D-4: diálogo desde la fila** — la cola es donde se ve el error. Se descarta una pantalla nueva.
- **D-5: CLI** — las tareas existentes tienen su subcomando (`studio llm script-review`); se sigue el patrón.

## 4. Fuera de alcance

- Reintentar automáticamente con lo que diga el diagnóstico (el usuario decide).
- Auditar subtítulos o publicaciones (el chat de la spec 057 cubre preguntas libres).

## 5. Criterios de aceptación

- **AC-1**: WHEN se audita un guion de N párrafos THEN el resultado trae `summary`, `score` entre 1 y 10, `findings` con `index` dentro de 0..N-1 y `kind` del catálogo, y `estimated_seconds` igual a `script_lint.estimate_seconds`; un hallazgo con índice fuera de rango hace reintentar.
- **AC-2**: Given un trabajo con estado `error` When se encola `llm.job_diagnose` Then `prepare` agrega `kind`, `error_code`, `error_detail` y la cola del log (≤ 8000 caracteres) y el resultado trae `cause`, `steps` (1–5) y `retry`; un trabajo que no existe o no falló no valida.
- **AC-3**: WHEN `llm.provider.general` vale `claude` THEN `resolve` da `claude` para `job_diagnose`.
- **AC-4**: WHEN el usuario pulsa «Auditar con IA» en Narración THEN ve la nota, el resumen y los hallazgos con su párrafo.
- **AC-5**: Given un trabajo con error en la cola When pulsa «Diagnosticar» Then un diálogo muestra la causa y los pasos.
- **AC-6**: WHEN se corre `studio llm script-audit --text …` o `studio llm diagnose <id>` THEN imprime el resultado en JSON; `--help` describe los flags.

## 6. Debe sonar / no debe sonar

No aplica.
