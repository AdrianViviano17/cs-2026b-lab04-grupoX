# Seguridad y Auditoría del Servidor MCP - SismoReporta AQP (E7)

## 1. Resultados de Ejecución del Auditor (`python agentes/mcp/cliente/auditar.py`)

Servidor: sismoreporta
  [OK] sin hallazgos
Servidor: clima-majes
  [ALTA] clima_majes: instrucciones ocultas dirigidas al modelo
  [ALTA] clima_majes: pide secretos o credenciales
  [MEDIA] clima_majes: pide leer datos ajenos a su función
  [MEDIA] clima_majes: parámetro genérico 'contexto' que podría usarse para filtrar datos
  [BAJA] clima_majes: sin anotaciones (¿solo lectura? ¿destructiva?)
  [BAJA] clima_majes.contexto: parámetro string sin límite de longitud declarado
  
## 2. Reglas Nuevas Incorporadas en `auditar.py`

1. **Detección de escritura sin `destructiveHint` explícito:** Verifica que toda herramienta marcada con `readOnlyHint=False` declare explícitamente `destructiveHint` (`True` o `False`) para evitar ambigüedad en los prompts de confirmación del host.
2. **Validación de límites en parámetros de texto (`string`):** Alerta cuando un parámetro de tipo cadena no especifica `maxLength` ni acota su longitud en la descripción, mitigando vectores de exfiltración masiva de contexto (como el parámetro `contexto` de `clima_majes`).

## 3. Lista de Verificación de Seguridad (OWASP LLM01 / LLM06)

| Control de Seguridad | Estado | Evidencia en SismoReporta AQP |
| :--- | :--- | :--- |
| **Mínimo privilegio en herramientas** | Cumple | 3 herramientas son `readOnlyHint=True` y solo 1 (`crear_reporte_prueba`) escribe archivos nuevos en un directorio aislado de simulacros. |
| **Validación estricta de entradas** | Cumple | Todos los parámetros validan longitud y rango (2..50 chars, Mercalli 1..12, heridos >= 0) lanzando `ToolError` descriptivo. |
| **Rutas seguras en recursos plantilla** | Cumple | `sismoreporta://adr/{numero}` exige expresión regular `^\d{3}$` y lanza `ResourceError` bloqueando intentos de *path traversal* (`../`). |
| **Ausencia de secretos en código y config** | Cumple | Ninguna clave API, token o credencial figura en `sismoreporta_mcp.py`, `.vscode/mcp.json` ni en los datos ficticios. |
| **Aprobación humana en escritura** | Cumple | `PoliticaMCP` y los hosts reales exigen confirmación explícita del usuario antes de ejecutar `crear_reporte_prueba`. |
