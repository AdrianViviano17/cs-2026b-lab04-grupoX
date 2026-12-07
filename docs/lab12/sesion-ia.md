# Registro de Sesión de Desarrollo Asistido por IA (E3)

* **Asistente utilizado:** GitHub Copilot / Gemini (modo agente guiado por `AGENTS.md` y `specs/hu-12/`).
* **Flujo seguido:** Especificación Gherkin (`spec.md`) → Plan técnico (`plan.md`) → Tareas (`tasks.md`) → TDD por tarea.

## Interacciones Registradas

| Tarea | Prompt Enviado | Resumen de Respuesta | Decisión del Equipo |
| :--- | :--- | :--- | :--- |
| **T0 (Spec)** | *"Genera spec.md en Gherkin para HU-12 priorizar reportes por gravedad y antigüedad con casos borde de duplicados y coordenadas fuera de Arequipa."* | Propuso 4 escenarios Gherkin y criterios de salida. | **Aceptada con ajustes:** Se añadió el umbral exacto de coordenadas de Arequipa (`[-17.30, -14.80]`, `[-75.10, -70.80]`). |
| **T1 (Pruebas)** | *"Ejecuta implementar-tarea para T1: escribe las pruebas en tests/test_priorizacion_antiguedad.py y verifica que fallan."* | Creó las 4 pruebas parametrizadas; `pytest` falló con `ModuleNotFoundError` (estado rojo esperado). | **Aceptada:** Pruebas fijadas antes de implementar el módulo. |
| **T2-T3 (Código)** | *"Implementa T2 y T3 en src/reportes/priorizacion_antiguedad.py reutilizando calcular_prioridad_reporte sin dependencias externas."* | Generó `ReporteConTiempo`, validación de bounding box Arequipa, deduplicación por UUID/huella y ordenamiento `(peso, timestamp)`. | **Corregida:** Inicialmente ordenaba por timestamp descendente (más reciente primero); se corrigió a ascendente para atender primero al más antiguo en espera. |
| **T4 (Calidad)** | *"Ejecuta verificar.py sobre priorizacion_antiguedad.py y corrige cualquier hallazgo de ruff, bandit o radon."* | Ejecutó las 7 compuertas obteniendo `7/7 compuertas aprobadas` (100% cobertura, complejidad Radon A). | **Aceptada:** Lista para revisión de Pull Request. |
