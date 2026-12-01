# 040: regresión visual con capturas de referencia

- **Qué**: sumar `expect(page).toHaveScreenshot()` en claro y oscuro para el shell y dos o tres secciones, con `mask` sobre tiempos y barras de progreso (docs/research/identidad-visual/06-hacer-cumplir.md).
- **Por qué no se hizo**: las capturas dependen del sistema y del motor del navegador; hay que decidir dónde se generan las referencias (este equipo, Windows) y cómo se actualizan.
- **Cuándo**: después de publicar la identidad.
- **Quién**: agente.
- **Qué la cierra**: una spec chica o la decisión de no hacerlo.
