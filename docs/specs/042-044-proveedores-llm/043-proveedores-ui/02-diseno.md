# Spec 043: diseño

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../process/WARNING/README.md) (ficha `043-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-043/` o `tmp/spec-043/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

## 1. Flujo antes y después

```mermaid
flowchart TD
    A["Ajustes > Asistente"] --> B["GET /llm/providers [AC-1]"]
    B --> C["Proveedor por tarea: 4 UISelect, llm.provider.grupo [AC-2]"]
    B --> D["ProviderCard por claude, codex, agy [AC-3]"]
    E["AssistantButton group=subtitles"] --> F{"proveedor del grupo listo"}
    F -->|"sí"| G["botón de IA"]
    F -->|"no [AC-4]"| H["enlace a #/settings?section=assistant"]
```

## 2. CLI y API

| Superficie | Entrada | Salida | Errores |
| :--- | :--- | :--- | :--- |
| `GET /llm/providers` | `refresh: bool = false` | `list[LlmProvider]` | — |

`LlmProvider` (pydantic): `id: str`, `installed: bool`, `logged_in: bool | None`, `plan: str | None`, `models: list[str]`, `personal_use_only: bool`, `experimental: bool`. `client/src/shared/api/schema.d.ts` se regenera con el script de siempre (con CRLF; memoria del proyecto).

## 3. Datos y migración

No aplica: `llm.provider.<grupo>` y `llm.model.<proveedor>` son de la 042.

## 4. Diseño por módulo

### 4.1 server: `api/routes/llm.py`

`providers(refresh: bool = False)` → `registry.status_all(refresh)`. El archivo está en 121 líneas.

### 4.2 client: `client/src/features/assistant/`

| Archivo | Contenido |
| :--- | :--- |
| `useAssistant.ts` | `useProviders(refresh)` (React Query, `['llm', 'providers']`, sin refresco periódico), `providerReady(provider, status)` y `assistantReady(status, providers, group)` |
| `ProviderTasks.tsx` (nuevo) | Cuatro `UISelect` con `useSetting('llm.provider.<grupo>', 'local')`; opciones: `local` y los instalados |
| `ProviderCard.tsx` (nuevo) | `UICard` con `UIStatusBadge` (instalado, sesión), plan, `UISelect` de modelo, el comando en `UIFixedValue` con «Copiar» y `UIButton` «Volver a comprobar»; Codex con `UIAlert` de uso personal |
| `AssistantSettings.tsx` | Suma `ProviderTasks` y las tarjetas debajo del modelo local |
| `AssistantButton.tsx` | Prop `group`; sin proveedor listo, `UILink` a `#/settings?section=assistant` con `llm.provider.login_needed` o `llm.provider.missing` |

Cada pantalla que usa `AssistantButton` pasa su grupo: Narración (`script`), Música (`music`), Subtítulos (`subtitles`) y Biblioteca (`publish`).

Comandos de login mostrados: `claude` y luego `/login`; `codex login`; `agy` (el primer arranque abre el navegador).

Estados: cargando (`UISkeleton`), error de la API (`UIAlert` con `error.process_failed`), sin CLIs instalados (las tarjetas dicen «No instalado» con el enlace a la página del CLI).

## 5. Textos

| Clave en `messages/{es,en,pt}.json` | Texto en es |
| :--- | :--- |
| `llm.provider.title` | Proveedor por tarea |
| `llm.provider.group.script` | Revisar el guion |
| `llm.provider.group.music` | Describir la música |
| `llm.provider.group.subtitles` | Subtítulos |
| `llm.provider.group.publish` | Publicar |
| `llm.provider.name.local` | Modelo local |
| `llm.provider.installed` / `.missing` | Instalado / No instalado |
| `llm.provider.logged_in` / `.logged_out` / `.login_unknown` | Con sesión / Sin sesión / El programa no informa la sesión |
| `llm.provider.plan` | Plan: {plan} |
| `llm.provider.model` / `.model_default` | Modelo / Predeterminado del programa |
| `llm.provider.login_command` | Para iniciar sesión, corre en una terminal: |
| `llm.provider.copy` / `.refresh` | Copiar / Volver a comprobar |
| `llm.provider.personal_use` | OpenAI permite este acceso solo para uso personal: no lo uses en un servicio comercial. |
| `llm.provider.login_needed` | Inicia sesión en {provider} |
| `llm.provider.not_installed` | Instala {provider} para usarlo |
