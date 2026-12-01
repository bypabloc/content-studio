# Spec 043, fase 2: Ajustes y botones

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `043-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-043/` o `tmp/spec-043/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: elegir el proveedor por tarea, ver cada CLI y que los botones de IA usen el proveedor de su tarea. **AC**: AC-2, AC-3, AC-4, AC-5. **Depende de**: fase 1.

## Ciclos TDD

#### Ciclo C2: Proveedor por tarea [AC-2, AC-5]

- **RED**: `client/tests/unit/src/features/assistant/AssistantSettings.test.tsx`
  - «AC-2: elegir Claude en Subtítulos guarda llm.provider.subtitles»: con `/llm/providers` simulado, el `UISelect` «Subtítulos» ofrece Modelo local, Claude, Codex y Antigravity; al elegir Claude se llama `PUT /settings/llm.provider.subtitles` con `claude`.
  - «AC-2: un proveedor no instalado no se ofrece».
- **GREEN**: `ProviderTasks.tsx`, `useAssistant.ts` (`useProviders`) y `AssistantSettings.tsx`; textos. Verify: `bun run --cwd client test -- AssistantSettings`.
- **REFACTOR**: ninguno.

#### Ciclo C3: tarjeta de proveedor [AC-3, AC-5]

- **RED**: `client/tests/unit/src/features/assistant/ProviderCard.test.tsx`
  - «AC-3: Claude con sesión muestra el plan y el modelo»; «AC-3: sin sesión muestra el comando y Copiar»; «AC-3: Codex muestra el aviso de uso personal»; «AC-3: Volver a comprobar pide refresh=true»; «AC-3: elegir haiku guarda llm.model.claude».
- **GREEN**: `ProviderCard.tsx`; textos. Verify: `bun run --cwd client test -- ProviderCard`.
- **REFACTOR**: ninguno.

#### Ciclo C4: botones de IA por tarea [AC-4]

- **RED**: `client/tests/unit/src/features/assistant/AssistantButton.test.tsx` y `useAssistant.test.ts`
  - «AC-4: con Claude sin sesión, enlace a Ajustes»; «AC-4: con Claude con sesión, botón aunque falte el modelo local»; «AC-4: con local, el comportamiento de hoy (enlace a Motores)».
- **GREEN**: `AssistantButton.tsx` (prop `group`), `assistantReady` y las pantallas que lo usan. Verify: `bun run --cwd client test`.
- **REFACTOR**: ninguno.

## Matriz e2e

| Archivo | Recorre | AC |
| :--- | :--- | :--- |
| `tests/e2e/settings/happy-assistant-providers.e2e.ts` | open settings, pick Claude for Subtitles, reload, still Claude; Claude card shows plan; Codex card shows the personal-use notice | AC-2, AC-3 |
| `tests/e2e/subtitles/neg-assistant-provider-logged-out.e2e.ts` | Subtitles set to Claude without session: no AI button, link goes to settings | AC-4 |
| `tests/e2e/narration/happy-assistant-cloud.e2e.ts` | Script set to Claude with session and no local model: "Revisar con IA" runs and shows the diff | AC-4 |
