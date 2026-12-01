# Specs (planes de implementación)

Planes efímeros: cada spec vive aquí mientras se implementa y su último commit borra la carpeta y su fila. Formato: [`.agents/rules/plan-format.md`](../../.agents/rules/plan-format.md). Plantilla: [`_plantilla/`](_plantilla/README.md) (`cp -r docs/specs/_plantilla docs/specs/<NN>-<slug>`; no lleva fila en esta tabla). Redactar: skill `crear-spec`; implementar: `execute-spec`; varias en secuencia: `run-specs`.

El estado del proyecto y lo ya implementado viven en [`docs/process/`](../process/README.md).

| Spec | Tipo | Escala | Rama | Estado |
| :--- | :--- | :--- | :--- | :--- |
| [040-identidad-visual](040-identidad-visual/README.md) | feature | Large | `feature/040-identidad-visual` | Implementada, sin commit (pruebas pendientes) |

El próximo número libre es **041**. Los números no se reutilizan: una spec cerrada deja su número en el historial de git.
