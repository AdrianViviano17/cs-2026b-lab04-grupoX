# Lista de verificación para revisar código asistido por IA

- [ ] El cambio implementa SOLO la tarea pedida y coincide con `spec.md` (criterios de aceptación).
- [ ] Las pruebas se escribieron antes y fallaban; ninguna prueba existente fue modificada.
- [ ] Reutiliza funciones del proyecto (`calcular_prioridad_reporte`) en lugar de duplicar reglas de negocio.
- [ ] Ninguna dependencia nueva fuera de `calidad/dependencias_aprobadas.txt` (sin *slopsquatting*).
- [ ] Sin `shell=True`, `eval`, `exec`, rutas o SQL armados con datos externos, ni secretos.
- [ ] Valida todos los casos borde de seguridad (reportes duplicados y coordenadas fuera de Arequipa).
- [ ] El equipo entiende y puede explicar cada línea (si no, no se fusiona).
- [ ] Compuertas de calidad en verde en la integración continua (`calidad.yml`).
- [ ] El commit o Pull Request indica explícitamente la asistencia de IA.
