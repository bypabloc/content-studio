---
prioridad: 10
estado: PEN
---

# Modelo caliente entre trabajos

- **Objetivo**: que una cola de narraciones o pistas no pague la carga del modelo en cada trabajo.
- **Alcance**: un proceso por motor que sigue vivo mientras haya trabajos de ese motor y libera la GPU al cambiar de motor o al vaciarse la cola, con el mismo candado (`gpu_lock.py`). Incluye `torch.compile` con `triton-windows` en ACE-Step si el proceso persiste.
- **Qué lo habilita hoy**: `common/process.use_venv`, `jobs/worker.py` y los tiempos por fase en el log de cada trabajo. Investigación: [rendimiento-8gb](../../research/rendimiento-8gb/README.md) §1.
- **Dependencias**: la spec de tiempos por fase (la línea base dice si vale la pena).
- **Preguntas abiertas**: ninguna hasta tener la medición.
