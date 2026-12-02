# Specs (planes de implementación)

Planes efímeros: cada spec vive aquí mientras se implementa y su último commit borra la carpeta y su fila. Formato: [`.agents/rules/plan-format.md`](../../.agents/rules/plan-format.md). Plantilla: [`_plantilla/`](_plantilla/README.md) (`cp -r docs/specs/_plantilla docs/specs/<NN>-<slug>`; no lleva fila en esta tabla). Redactar: skill `crear-spec`; implementar: `execute-spec`; varias en secuencia: `run-specs`.

El estado del proyecto y lo ya implementado viven en [`docs/process/`](../process/README.md).

| Spec | Tipo | Escala | Rama | Estado |
| :--- | :--- | :--- | :--- | :--- |
| [048-motion-base](048-052-motion/048-motion-base/README.md) | feature | Large | `feature/048-motion-base` | IMP |
| [049-estilo-a-tema](048-052-motion/049-estilo-a-tema/README.md) | feature | Medium | `feature/049-estilo-a-tema` | IMP |
| [050-motion-audio](048-052-motion/050-motion-audio/README.md) | feature | Medium | `feature/050-motion-audio` | IMP |
| [051-motion-ui](048-052-motion/051-motion-ui/README.md) | feature | Large | `feature/051-motion-ui` | IMP |
| [052-motion-mcp](048-052-motion/052-motion-mcp/README.md) | feature | Small | `feature/052-motion-mcp` | PEN |

El próximo número libre es **055**. Los números no se reutilizan: una spec cerrada deja su número en el historial de git.
