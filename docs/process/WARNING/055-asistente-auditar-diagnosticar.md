# 055: auditar el guion y diagnosticar trabajos son tareas nuevas del asistente

- **Contexto**: el lote 055–059 suma tareas que no corrigen, sino que informan. Había que decidir si ampliar `script_review`, de dónde sale la duración y qué proveedor usa el diagnóstico.
- **Elegida**: `script_audit` (grupo `script`) devuelve nota, gancho y hallazgos por párrafo; la duración la calcula `script_lint.estimate_seconds` y `check` rechaza índices que no existen. `job_diagnose` arma en `prepare` el contexto del trabajo (tipo, params acortados a 300 caracteres por valor, error y las últimas 200 líneas del log, máx. 8000 caracteres) y usa el grupo nuevo `general` (`llm.provider.general`). El diagnóstico se abre desde la fila del trabajo con error en la cola. CLI: `studio llm script-audit` y `studio llm diagnose <id>`.
- **Descartadas**: ampliar `script_review` (cambiaría su diff por párrafo); pedir la duración al modelo (el código la mide); mandar el log completo (los CLIs tienen tope de entrada y la causa está al final); usar el grupo `script` para el diagnóstico (no es de ninguna sección).
- **Cómo revertir**: quitar `script_audit` y `job_diagnose` de `TASKS` (`llm/task_main.py`) y de `GROUPS`, y los componentes `ScriptAudit` y `JobDiagnosis`.
- **Cómo comprobarla**: `uv run studio llm script-audit --provider claude --text "Hola. Hoy te muestro algo."` y `uv run studio llm diagnose <id de un trabajo con error>`.
- **Verificación**: el `app-check` de la app real de esta spec se corre una vez, junto con el de las demás, en la verificación integral del lote (spec 059); aquí pasaron los e2e y las corridas reales con ChatGPT, Claude y Codex.
- **Pendiente**: ninguno.
