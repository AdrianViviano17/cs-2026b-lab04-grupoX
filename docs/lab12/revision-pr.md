# Revisión del Pull Request — HU-12 (SismoReporta AQP)

## 1. Lista de verificación aplicada (`calidad/revision_pr.md`)
- [x] El cambio implementa SOLO la tarea pedida y coincide con `specs/hu-12/spec.md`.
- [x] Las pruebas se escribieron antes (`T1`) y fallaban; ninguna prueba existente fue modificada.
- [x] Reutiliza `calcular_prioridad_reporte()` de `src/reportes/servicio_sismos.py` en lugar de duplicar reglas.
- [x] Ninguna dependencia nueva fuera de `calidad/dependencias_aprobadas.txt`.
- [x] Sin `shell=True`, `eval`, `exec`, rutas o SQL armados con datos externos, ni secretos.
- [x] Valida reportes duplicados y coordenadas fuera de Arequipa (`[-17.30, -14.80]`, `[-75.10, -70.80]`).
- [x] El equipo entiende y puede explicar cada línea antes de fusionar.
- [x] Compuertas de calidad en verde (`7/7` en GitHub Actions).
- [x] Los commits indican explícitamente la asistencia de IA.

## 2. Comparación: Revisión Automática (IA) vs. Revisión Humana

| Aspecto | Hallazgo de la IA | Hallazgo Humano (Integrante) | Coincidencia / Acción |
| :--- | :--- | :--- | :--- |
| **Longitud de línea (PEP 8)** | Detectó `E501` (> 100 caracteres) en la condición de deduplicación. | Confirmó el aviso de Ruff. | **Coincidieron:** Se extrajo `duplicado_huella` para mejorar legibilidad. |
| **Orden de antigüedad** | Inicialmente sugirió ordenar `timestamp` descendente (más reciente primero). | Detectó que en emergencias sísmicas debe atenderse primero el reporte **más antiguo** en espera. | **Solo humano:** Se corrigió a orden ascendente (`item[1]`). |
| **Regla de foto en prioridad crítica** | Asumió que `intensidad=7, heridos=1` sin foto daba `CRITICA`. | Verificó en `servicio_sismos.py` que se requiere `tiene_foto=True` para `CRITICA` (issue #02). | **Solo humano:** Se alineó el caso de prueba `test_01` con la regla vigente del dominio. |
| **Falso positivo de seguridad** | Sugirió añadir validación de tipo `isinstance(latitud, float)` en tiempo de ejecución. | Se descartó porque los tipos ya están anotados y validados por contrato. | **Falso positivo de IA:** No se aplicó para evitar complejidad innecesaria. |
