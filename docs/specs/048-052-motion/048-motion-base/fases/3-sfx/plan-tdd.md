# Spec 048, fase 3: SFX sintetizados

> **Decisiones y pendientes al ejecutar**: quien implemente esta spec puede tomar **todas las decisiones técnicas** que necesite, sin detenerse a pedir confirmación.
> Cada una queda anotada en [`docs/process/WARNING/`](../../../../../process/WARNING/README.md) (ficha `048-<tema>.md` con contexto, elegida, descartadas, cómo revertir y cómo comprobarla, y su fila en el README de la carpeta).
> Toda revisión pendiente queda en [`docs/process/PENDING/`](../../../../../process/PENDING/README.md) (ficha y fila, con qué la cierra).
>
> **Datos del usuario: solo los que crea esta spec**. La spec no borra ni sobrescribe voces grabadas (`server/data/narration/voz/`), voces construidas, salidas de `out/` ni modelos descargados que ella no creó. Sus pruebas escriben en carpetas nuevas (`out/<herramienta>/spec-048/` o `tmp/spec-048/`). Si algo parece exigir tocar datos existentes, no se decide al ejecutar: es un `blocked — user-data` y se pregunta. Los cambios locales o sin rastrear del checkout principal no son de la spec: no se tocan y no bloquean.

**Objetivo**: los 11 sonidos del mapa de violet-night se generan con stdlib, deterministas. **AC**: AC-6. **Depende de**: nada.

## Ciclos TDD

Ordenados por dependencia. La numeración de ciclos es global a la spec; todo AC queda cubierto por al menos un ciclo.

#### Ciclo C6: síntesis de SFX [AC-6]

- **RED**: `server/tests/unit/src/content_studio/motion/test_sfx.py::test_ac6_sfx_files` y `test_ac6_sfx_not_rewritten`
  - WHEN `sfx.ensure(tmp_path)` corre dos veces THEN hay 11 WAV mono de 16 bits a 48 kHz, con los mismos bytes, duración entre 15 ms y 2,5 s y pico ≤ -1 dBFS (medido con `wave` y `array`), y la segunda corrida no cambia su `mtime` [AC-6].
  - Falla por el motivo esperado, no por setup.
- **GREEN**: `server/src/content_studio/motion/sfx.py`: osciladores seno, ruido con semilla fija y filtro de un polo, envolventes ADSR, normalización a -1 dBFS; un generador por tipo (`pan`: ruido filtrado con barrido; `land`: seno grave con caída; `reveal`: ruido inverso; `pop`: seno corto con glide; `type` y `count`: clic de ruido de 15–30 ms; `click`; `rise`: barrido ascendente; `chime`: dos senos armónicos; `page`: ruido de banda media; `switch`). Verify: `uv run pytest server/tests/unit/src/content_studio/motion/test_sfx.py -q`.
- **REFACTOR**: si pasa de 300 líneas, separar `sfx_voices.py` con los generadores.

## Matriz e2e

No aplica.
