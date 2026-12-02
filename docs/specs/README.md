# Specs (planes de implementación)

Planes efímeros: cada spec vive aquí mientras se implementa y su último commit borra la carpeta y su fila. Formato: [`.agents/rules/plan-format.md`](../../.agents/rules/plan-format.md). Plantilla: [`_plantilla/`](_plantilla/README.md) (`cp -r docs/specs/_plantilla docs/specs/<NN>-<slug>`; no lleva fila en esta tabla). Redactar: skill `crear-spec`; implementar: `execute-spec`; varias en secuencia: `run-specs`.

El estado del proyecto y lo ya implementado viven en [`docs/process/`](../process/README.md).

| Spec | Tipo | Escala | Rama | Estado |
| :--- | :--- | :--- | :--- | :--- |
| [055](055-059-asistente-ampliado/055-auditar-y-diagnosticar/README.md) auditar y diagnosticar | feature | Medium | `feature/055-auditar-y-diagnosticar` | PEN |
| [056](055-059-asistente-ampliado/056-crear-con-ia/README.md) crear con IA | feature | Medium | `feature/056-crear-con-ia` | PEN |
| [057](055-059-asistente-ampliado/057-chat-del-asistente/README.md) chat del asistente | feature | Large | `feature/057-chat-del-asistente` | PEN |
| [058](055-059-asistente-ampliado/058-cuentas-y-cuota/README.md) cuentas y cuota | feature | Medium | `feature/058-cuentas-y-cuota` | PEN |
| [059](055-059-asistente-ampliado/059-verificacion-integral/README.md) verificación integral | test | Micro | `test/059-verificacion-integral` | PEN |

El próximo número libre es **060**. Los números no se reutilizan: una spec cerrada deja su número en el historial de git.
