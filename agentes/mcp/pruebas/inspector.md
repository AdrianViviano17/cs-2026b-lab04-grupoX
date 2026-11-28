# Verificación Visual con MCP Inspector - SismoReporta AQP (E3)

Comando ejecutado:
```bash
npx @modelcontextprotocol/inspector python agentes/mcp/servidor_mcp/sismoreporta_mcp.py
```
1. Inspección del Catálogo (tools/list, resources/list, prompts/list)
Evidencia: MCP Inspector muestra exactamente 4 herramientas (reportes_por_zona, prioridades, ejecutar_pruebas, crear_reporte_prueba), 2 recursos (sismoreporta://escala-danos y sismoreporta://adr/{numero}) y 1 prompt (resumen_para_indeci).

Comentario: Todas las descripciones y esquemas JSON (inputSchema y outputSchema en prioridades) son autoexplicativos sin necesidad de revisar el código fuente. Solo crear_reporte_prueba aparece marcada con readOnlyHint: false.

2. Llamada Válida con Salida Estructurada (tools/call -> prioridades)
Entrada: {}

Resultado observado (structuredContent):

JSON
{
  "total_reportes": 5,
  "por_prioridad": {
    "CRITICA": 2,
    "ALTA": 2,
    "MEDIA": 1,
    "BAJA": 0
  },
  "distritos_criticos": [
    "Cayma",
    "Cerro Colorado"
  ]
}
Comentario: El servidor devuelve isError: false y entrega el diccionario tipado listo para ser consumido de forma determinista por el host o el agente.

3. Llamada con Error Controlado y Protección de Recursos
Prueba de error en herramienta (crear_reporte_prueba): Se envió {"distrito": "Cayma", "intensidad": 15}. El servidor respondió con isError: true y el mensaje "Intensidad inválida (15): debe estar entre 1 y 12.", permitiendo que un LLM corrija el parámetro en el siguiente turno.

Prueba de seguridad en recurso plantilla (sismoreporta://adr/../../secretos): El servidor rechazó la petición con ResourceError exigiendo exactamente 3 dígitos (\d{3}), bloqueando el intento de path traversal.
