# Catálogo del Servidor MCP - SismoReporta AQP (Caso 8)

## 1. Matriz de Capacidades y Primitivas (Protocolo MCP 2026-07-28)

| Capacidad | Primitiva MCP | ¿Escribe? | Justificación |
| :--- | :--- | :---: | :--- |
| **Consultar reportes por distrito** | Herramienta `reportes_por_zona` | No (`readOnlyHint=True`) | Consulta parametrizada elegida por el modelo cuando necesita filtrar emergencias por jurisdicción de Arequipa (máx. 20 registros). |
| **Resumen estadístico de prioridades** | Herramienta `prioridades` | No (`readOnlyHint=True`) | Cálculo agregado con salida tipada (`outputSchema` / `structuredContent`) que devuelve el conteo por nivel (`CRITICA`, `ALTA`, `MEDIA`, `BAJA`). |
| **Verificar estado de pruebas** | Herramienta `ejecutar_pruebas` | No (`readOnlyHint=True`) | Ejecuta la suite `pytest` del dominio para comprobar integridad antes o después de cambios sin alterar archivos. |
| **Registrar reporte de simulacro** | Herramienta `crear_reporte_prueba` | **Sí** (solo creación) | Única herramienta con efecto de escritura (`readOnlyHint=False`, `destructiveHint=False`). Crea archivos aislados `REP-MCP-NN.json` para simulacros del COER; nunca sobrescribe ni borra código o datos reales. |
| **Escala de daños e intensidades** | Recurso `sismoreporta://escala-danos` | No | Contexto normativo estable del COER Arequipa controlado por la aplicación host. |
| **Decisiones de arquitectura (ADR)** | Recurso plantilla `sismoreporta://adr/{numero}` | No | Documentación técnica del repositorio accesible bajo demanda por código de 3 dígitos (`009`, `010`, `011`). |
| **Boletín ejecutivo para INDECI** | Prompt `resumen_para_indeci` | No | Plantilla estandarizada invocada explícitamente por el operador humano para redactar reportes oficiales. |

## 2. Justificación de Seguridad en Escritura
La herramienta `crear_reporte_prueba` cumple el principio de **mínimo privilegio** y reversibilidad:
1. Escribe exclusivamente dentro de un directorio dedicado de simulacros (`datos_mcp/reportes_prueba/`) con nombres secuenciales autogenerados (`REP-MCP-01.json`, `REP-MCP-02.json`, etc.), impidiendo la sobrescritura de archivos previos.
2. Valida estrictamente los rangos físicos (`intensidad` entre 1 y 12, `heridos >= 0`, `distrito` entre 3 y 50 caracteres) lanzando `ToolError` ante cualquier dato inválido.
3. Está anotada explícitamente con `read_only_hint=False` para que el host o la política del agente exija aprobación humana antes de ejecutarla.  
