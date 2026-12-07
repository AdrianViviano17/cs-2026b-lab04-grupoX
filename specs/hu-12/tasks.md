# Tareas de Implementación HU-12

- [ ] **T1 (Pruebas en rojo):** Crear `tests/test_priorizacion_antiguedad.py` cubriendo los 4 escenarios Gherkin (orden gravedad+antigüedad, deduplicación, coordenadas fuera de Arequipa y entradas borde) y confirmar que fallan antes de escribir el código.
- [ ] **T2 (Validación geográfica y clasificación):** Implementar `es_coordenada_arequipa()` y reutilizar `calcular_prioridad_reporte()` en `src/reportes/priorizacion_antiguedad.py`.
- [ ] **T3 (Deduplicación y ordenamiento):** Implementar `priorizar_reportes_cola()` con deduplicación temporal y ordenamiento determinista `(peso_prioridad, timestamp)`.
- [ ] **T4 (Verificación integral):** Ejecutar `python calidad/verificar.py src/reportes/priorizacion_antiguedad.py tests/test_priorizacion_antiguedad.py` y comprobar 7/7 compuertas en verde.
