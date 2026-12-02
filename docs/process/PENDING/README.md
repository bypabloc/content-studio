# Revisiones pendientes que no bloquean

Lo que se revisa **después** y no impide pasar a `main`: una observación de la verificación, una mejora que quedó fuera de alcance, una escucha comparada que el usuario hará con calma. Cada ficha dice cuándo toca, quién la hace y qué la cierra, y se borra al cerrarla, con su fila. Lo que sí bloquea va en [`../WARNING/`](../WARNING/README.md).

Nombre: `<spec>-<tema>.md`. Formato:

```markdown
# <spec>: <qué revisar en una línea>

- **Qué**: la observación o el pendiente.
- **Por qué no se hizo**: fuera de alcance, falta un dato, decisión del usuario.
- **Cuándo**: antes o después de publicar; con qué spec o evento.
- **Quién**: agente o usuario.
- **Qué la cierra**: comando, prueba o decisión.
```

| Ficha | Qué | Cuándo | Quién |
| :--- | :--- | :--- | :--- |
| [058-segunda-cuenta-real](058-segunda-cuenta-real.md) | Probar «Agregar otra cuenta» y «Usar …» con una segunda cuenta real de ChatGPT | Cuando haya una segunda cuenta | Usuario |
| [059-app-check-dialogo-convertir](059-app-check-dialogo-convertir.md) | `pickPaths` no interceptó el diálogo de Convertir en app-check: se abrió el nativo | Antes de otro escenario con archivos | Agente |
| [059-chat-lista-contraste](059-chat-lista-contraste.md) | Lista del chat con poco contraste en oscuro y títulos largos en tres líneas | Próximo pulido de la UI | Agente |
| [hooks-en-codex](hooks-en-codex.md) | Aprobar en `/hooks` de Codex los guards del proyecto y comprobar que bloquean (también en Antigravity) | Al usar Codex | Usuario |
| [043-contraste-y-plural](043-contraste-y-plural.md) | Insignias verdes poco legibles en oscuro y «1 sugerencias» en la revisión del guion | Próximo pulido de la UI | Agente |
| [limpieza-carpetas-huerfanas](limpieza-carpetas-huerfanas.md) | Más de 150 carpetas huérfanas en `content-studio-worktrees/` que Synapse no deja borrar | Cuando quieras | Usuario |
| [e2e-hablantes-intermitente](e2e-hablantes-intermitente.md) | `shell/happy-deeplink` y `editor/happy-logo-keyframes-export` fallaron una vez con 6 workers; con 1 pasan (el de hablantes ya se corrigió) | Si vuelven a fallar | Agente |
| [047-bordes-del-tramo-sugerido](047-bordes-del-tramo-sugerido.md) | El tramo sugerido puede quedar con más silencio inicial que el que pide el chequeo | Si el aviso aparece seguido | Agente |
| [048-fuentes-sin-red](048-fuentes-sin-red.md) | Inter Tight se baja de Google Fonts en cada render: sin red, el render de motion falla | Antes de prometer motion sin conexión | Agente |
| [051-etiquetas-de-props](051-etiquetas-de-props.md) | El formulario de Motion muestra el nombre de cada prop del catálogo, sin traducir | Próximo pulido de motion | Agente |
| [uichart-carga-perezosa-intermitente](uichart-carga-perezosa-intermitente.md) | El test de carga perezosa de `UIChart` vence a los 5 s cuando la CPU está ocupada | Si vuelve a fallar | Agente |
