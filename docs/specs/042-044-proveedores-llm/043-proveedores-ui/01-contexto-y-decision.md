# Spec 043: contexto y decisión

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `043-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-043/` o `tmp/spec-043/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Precondición

```bash
git log origin/dev --merges --oneline | grep -q 'feature/042-proveedores-llm' || echo FALLA
git cat-file -e origin/dev:server/src/content_studio/llm/providers/registry.py || echo FALLA
```

## 2. Contexto

Tras la 042, el server sabe correr cada tarea con `local`, `claude`, `codex` o `agy` según `llm.provider.<grupo>`, pero la app solo muestra el modelo local: no hay forma de elegir el proveedor ni de ver si un CLI tiene sesión, y los botones de IA llevan a Motores si falta el modelo local aunque la tarea vaya a Claude.

### Términos

| Término | Significado | En el código |
| :--- | :--- | :--- |
| Grupo de tareas | `script`, `music`, `subtitles`, `publish` | `GROUPS` (042) |
| Estado de un proveedor | `installed`, `logged_in`, `plan`, `models`, `personal_use_only`, `experimental` | `registry.status_all` |

### Hallazgos de la exploración

- **Ajustes > Asistente** tiene el interruptor, el modelo local y la espera (`client/src/features/assistant/AssistantSettings.tsx`).
- **`AssistantButton`** decide con `assistantReady(status)`, que solo mira el runtime local (`useAssistant.ts`).
- **Los e2e simulan la API** con `tests/e2e/support/llm.ts` y `tests/e2e/_api/llm/*.json`.
- **`useSetting`** lee y escribe una preferencia por `/settings/{key}` (`shared/hooks/useSetting`).
- **Ya hay `openUrl`** de `@tauri-apps/plugin-opener` (`features/engines/HfTokenField.tsx`).

## 3. Solución

- Una ruta `GET /llm/providers` con el estado del registro.
- Ajustes > Asistente: «Proveedor por tarea» y una tarjeta por proveedor.
- `AssistantButton` con el grupo de su tarea.

Cada decisión pasó la escalera de plan-format.md §0:

- **D-1** — el estado ya existe en la 042; la ruta solo lo expone. Se descarta meterlo en `/llm/status`: ese se refresca cada 5 s con el modelo caliente y relanzaría los CLIs.
- **D-2** — `UISelect` y `useSetting` ya existen; cuatro selectores, uno por grupo. Se descarta un selector por tarea (seis): las de subtítulos comparten pantalla.
- **D-3** — `UICard`, `UIStatusBadge` y `UIAlert` del catálogo. Se descarta una página nueva: cabe en Ajustes.
- **D-4** — un parámetro más en el componente que ya está en cada pantalla.
- **D-5** — abrir una terminal desde Tauri pediría un permiso nuevo y depende de la shell del usuario.

## 4. Fuera de alcance

- Sign in with ChatGPT (botón y estado): spec [044](../044-sign-in-chatgpt/README.md).
- La cuota restante: `docs/process/02-next/03-llm-cuota-visible.md` (la deja la 042).
- Instalar los CLIs desde Motores.
- Cambiar el proveedor desde el botón de IA de cada pantalla.

## 5. Criterios de aceptación

- **AC-1**: WHEN el client pide `GET /llm/providers` THEN recibe la lista de la 042 (sin correo); con `?refresh=true` el server relanza los CLIs.
- **AC-2**: WHEN el usuario elige «Claude» en «Subtítulos» de Ajustes > Asistente THEN se guarda `llm.provider.subtitles = claude` y al volver a la pantalla sigue elegido; cada selector ofrece los proveedores instalados más `local`.
- **AC-3**: Given un proveedor de suscripción When se abre Ajustes Then su tarjeta dice instalado o no, con sesión, sin sesión o «no informa», su plan, un selector de modelo (guarda `llm.model.<proveedor>`, con «Predeterminado del CLI»), el comando para iniciar sesión con «Copiar» y «Volver a comprobar»; la de Codex muestra el aviso de uso personal.
- **AC-4**: Given «Subtítulos» con Claude sin sesión When se abre el editor de subtítulos Then el botón de IA no aparece y en su lugar un enlace «Inicia sesión en Claude» lleva a Ajustes > Asistente; con Claude con sesión, el botón funciona aunque el modelo local no esté instalado.
- **AC-5**: WHEN la app se recorre en claro y oscuro THEN la sección nueva no rompe el diseño (e2e y `app-check`, capturas revisadas por `image-reader`).

## 6. Debe sonar / no debe sonar

No aplica.
