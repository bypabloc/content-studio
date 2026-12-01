# Specs (planes de implementación)

Planes efímeros: cada spec vive aquí mientras se implementa y su último commit borra la carpeta y su fila. Formato: [`.agents/rules/plan-format.md`](../../.agents/rules/plan-format.md). Plantilla: [`_plantilla/`](_plantilla/README.md) (`cp -r docs/specs/_plantilla docs/specs/<NN>-<slug>`; no lleva fila en esta tabla). Redactar: skill `crear-spec`; implementar: `execute-spec`; varias en secuencia: `run-specs`.

El estado del proyecto y lo ya implementado viven en [`docs/process/`](../process/README.md).

| Spec | Tipo | Escala | Rama | Estado |
| :--- | :--- | :--- | :--- | :--- |
| [042-proveedores-server](042-044-proveedores-llm/042-proveedores-server/README.md) | feature | Large | `feature/042-proveedores-llm` | IMP |
| [043-proveedores-ui](042-044-proveedores-llm/043-proveedores-ui/README.md) | feature | Medium | `feature/043-proveedores-ui` | PEN |
| [044-sign-in-chatgpt](042-044-proveedores-llm/044-sign-in-chatgpt/README.md) | feature | Large | `feature/044-sign-in-chatgpt` | PEN |

El próximo número libre es **045**. Los números no se reutilizan: una spec cerrada deja su número en el historial de git.
