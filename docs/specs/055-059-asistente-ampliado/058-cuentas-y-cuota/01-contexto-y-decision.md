# Spec 058: contexto y decisión

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `NN-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-NN/` o `tmp/spec-NN/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Precondición

```bash
git log origin/dev --merges --oneline | grep -q 'feature/055-auditar-y-diagnosticar' || echo FALLA
```

## 2. Contexto

`docs/process/02-next/03-llm-cuota-visible.md` y `04-chatgpt-varias-cuentas.md` esperan desde las specs 042 y 044. Sin cuota visible, el usuario se entera de que se acabó cuando una tarea falla con `llm_quota_exceeded`. Con una sola cuenta de ChatGPT, cambiar de cuenta obliga a cerrar sesión y volver a entrar.

### Hallazgos de la exploración

- **Codex**: `CodexProvider.status` ya lanza `app-server` con `_rpc` para `account/read` y `model/list`; `account/rateLimits/read` da el porcentaje usado de la ventana de 300 min y de la semanal (PoC, `docs/research/suscripciones-ia/02-pruebas-de-concepto.md`).
- **Claude**: `--output-format stream-json --verbose` emite `rate_limit_event` (`status`, `resetsAt`, `rateLimitType`) y la misma línea `result` final que `json`; `base.json_lines` ya lee JSONL.
- **ChatGPT**: la preview solo informa la cuota al agotarse (`usage_limit_exceeded`, `chatgpt._error`).
- **Cuenta de ChatGPT**: un solo registro en `secret.chatgpt.account` (`chatgpt/store.py`); `login.start` reusa el `client_id` del registro.

## 3. Solución

- **D-1: Codex en `status`** — el `app-server` ya corre; se descarta guardarlo tras cada tarea.
- **D-2: Claude por stream-json** — el único lugar donde Claude lo informa. Se descarta `claude /usage` (interactivo).
- **D-3: ChatGPT al agotarse** — no hay otro dato; se descarta estimar con tokens.
- **D-4: activa + guardadas** — no cambia `oauth` ni `access_token` (siguen leyendo la activa). Se descarta un registro por tarea: complica `resolve` sin un caso real.

## 4. Fuera de alcance

- Cuota de Antigravity (no la expone).
- Una cuenta de ChatGPT distinta por tarea.

## 5. Criterios de aceptación

- **AC-1**: WHEN Codex tiene sesión THEN `status` trae `quota` con `used_percent` y `resets_at` de la ventana principal y la semanal.
- **AC-2**: WHEN una tarea con Claude termina THEN `llm.quota.claude` guarda `status`, `resets_at` y `type` del último `rate_limit_event`, y el texto de la respuesta es el mismo que con `json`.
- **AC-3**: WHEN ChatGPT responde `usage_limit_exceeded` THEN `llm.quota.chatgpt` guarda la hora y `status` lo informa; la tarjeta de cada proveedor muestra la cuota.
- **AC-4**: Given una cuenta activa When termina el login de otra Then la anterior queda en `saved`; `switch(subject)` intercambia la activa; `forget(subject)` borra una guardada.
- **AC-5**: WHEN el usuario elige otra cuenta en la tarjeta de ChatGPT THEN pasa a ser la activa y la lista muestra las dos.

## 6. Debe sonar / no debe sonar

No aplica.
