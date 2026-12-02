# Lote 048–052: motion graphics con Remotion

Cinco specs para que content-studio haga videos de motion graphics con Remotion, imite estilos de referencia midiéndolos y los una con su narración, su música y sus subtítulos. Base: la guía [`docs/research/remotion-video/`](../../research/remotion-video/README.md). Formato: [`plan-format.md`](../../../.agents/rules/plan-format.md) §2 (lote). Se ejecutan en orden con `run-specs`; cada una es una rama y un PR a `dev`.

| Spec | Qué deja | Depende de | Rama |
| :--- | :--- | :--- | :--- |
| [048-motion-base](048-motion-base/README.md) | Motor `remotion` bajo demanda con licencia, `server/motion/` con el tema violet-night, `motion.render` y `studio motion render`, regla y skill oficial | ninguna | `feature/048-motion-base` |
| [049-estilo-a-tema](049-estilo-a-tema/README.md) | `studio motion analyze`, `pick` y `compare`, y la skill `estilo-a-tema` | 048 | `feature/049-estilo-a-tema` |
| [050-motion-audio](050-motion-audio/README.md) | Narración, música y subtítulos por palabra en `violet-night-narrated`, a -14 LUFS | 048 | `feature/050-motion-audio` |
| [051-motion-ui](051-motion-ui/README.md) | Sección Motion con formulario desde el esquema, cuadros fijos de vista previa y licencia en Motores | 048, 050 | `feature/051-motion-ui` |
| [052-motion-mcp](052-motion-mcp/README.md) | Herramientas MCP y verificación integral del lote; borra esta carpeta | 048–051 | `feature/052-motion-mcp` |

## Decisiones del usuario (2026-12-01)

- Remotion entra como **motor bajo demanda** con su licencia aceptada antes de instalar; el instalador no lo trae.
- El primer tema es **violet-night**, una de las familias de la guía.

## Decisiones que cruzan el lote

- El estilo vive en tokens medidos, componentes que solo leen tokens y reglas cortas; el prompt de un video solo nombra componentes, props y cuadros (guía, §2).
- Todo trabajo de motion es de CPU; lo que carga un modelo (narración, música, transcripción) sigue con el turno de la GPU.
- La vista previa son cuadros fijos renderizados en el server, no `@remotion/player` en el client.
- Nada de datos personales, logos ni fotos reales en los temas versionados.
