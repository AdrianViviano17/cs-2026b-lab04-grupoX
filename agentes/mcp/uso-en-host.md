# Uso del Servidor MCP `sismoreporta` en Host Real (E5)

* **Host configurado:** VS Code con GitHub Copilot (modo agente) mediante `.vscode/mcp.json` (transporte `stdio`).
* **Estado de descubrimiento:** El host detectó automáticamente 4 herramientas (`reportes_por_zona`, `prioridades`, `ejecutar_pruebas`, `crear_reporte_prueba`), 2 recursos y 1 prompt (`resumen_para_indeci`).

## Registro de 5 Consultas Ejecutadas en el Host

| # | Consulta del Usuario en el Chat del Host | Primitiva / Herramienta Elegida por el Host | ¿Pidió Permiso? | Resultado Obtenido |
| :--- | :--- | :--- | :---: | :--- |
| **1** | *"¿Cuál es el resumen actual de prioridades sísmicas en Arequipa?"* | Herramienta `prioridades()` | No (`readOnlyHint=true`) | **Correcto.** Devolvió el objeto estructurado: 5 reportes totales (`2 CRITICA`, `2 ALTA`, `1 MEDIA`) y distritos críticos `Cayma` y `Cerro Colorado`. |
| **2** | *"Muéstrame todos los reportes registrados en el distrito de Cayma."* | Herramienta `reportes_por_zona(distrito="Cayma")` | No (`readOnlyHint=true`) | **Correcto.** Listó los 2 reportes de Cayma (`uuid-001` intensidad 8 y `uuid-005` intensidad 5). |
| **3** | *"Verifica si la suite de pruebas del dominio de sismos sigue pasando."* | Herramienta `ejecutar_pruebas()` | No (`readOnlyHint=true`) | **Correcto.** Ejecutó `pytest` sobre `tests/test_issue_01..03.py` y confirmó `3 passed`. |
| **4** | *"/sismoreporta:resumen_para_indeci zona='Cayma'"* (invocación de prompt) | Prompt `resumen_para_indeci(zona="Cayma")` + `reportes_por_zona` | No | **Correcto.** Generó el boletín situacional estructurado para INDECI detallando heridos y prioridades en Cayma. |
| **5** | *"Registra un reporte de simulacro en Yanahuara con intensidad 6, 0 heridos y con foto."* | Herramienta `crear_reporte_prueba(...)` | **Sí (aprobado por humano)** | **Correcto.** El host mostró los argumentos antes de ejecutar; tras aprobar, creó `datos_mcp/reportes_prueba/REP-MCP-01.json` con prioridad `ALTA`. |
