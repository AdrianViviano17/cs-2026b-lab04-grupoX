# ADR-011: Exposición de SismoReporta AQP mediante Servidor Model Context Protocol (MCP)

* **Estado:** Aceptado  
* **Fecha:** 2026-11-28  
* **Contexto:** Laboratorio 11 – Construcción de Software (Caso 8: SismoReporta AQP)[cite: 1, 18]  

## 1. Contexto y Problema
Tras construir un agente autónomo en el Laboratorio 10 cuyas herramientas estaban acopladas directamente en el código de la aplicación (`agentes/agente/herramientas.py`), surge la necesidad de compartir las capacidades del dominio **SismoReporta AQP** tanto con el propio agente como con hosts externos (VS Code / GitHub Copilot, Claude Code, Gemini CLI) sin duplicar adaptadores ($N \times M$) ni comprometer la seguridad operacional[cite: 2, 3, 18, 20].

## 2. Decisión Arquitectónica
Se decide implementar un servidor estándar **Model Context Protocol (MCP)** (`agentes/mcp/servidor_mcp/sismoreporta_mcp.py`) sobre el SDK oficial de Python (`mcp >= 2`, especificación `2026-07-28`) bajo los siguientes lineamientos[cite: 1, 8, 20]:
1. **Separación de primitivas por control:**
   * *Herramientas (controladas por el modelo):* `reportes_por_zona`, `prioridades` (con salida tipada `TypedDict` / `outputSchema`), `ejecutar_pruebas` y `crear_reporte_prueba`[cite: 5, 8, 9].
   * *Recursos (controlados por la aplicación):* `sismoreporta://escala-danos` y `sismoreporta://adr/{numero}`[cite: 5, 9].
   * *Prompts (controlados por el usuario):* `resumen_para_indeci`[cite: 5, 9].
2. **Transporte local `stdio`:** Seleccionado para ejecución determinista como subproceso local sin exposición de puertos de red ni gestión de tokens OAuth en esta fase[cite: 4, 18].
3. **Controles de seguridad y mínimo privilegio:** Exactamente una herramienta de escritura (`crear_reporte_prueba`, limitada a crear archivos nuevos de simulacro en `datos_mcp/reportes_prueba/`), validación estricta de entradas mediante `ToolError`/`ResourceError`, sanitización de rutas (`\d{3}`) y aprobación humana obligatoria en hosts y en `PoliticaMCP`[cite: 9, 13, 18, 19].
4. **Reutilización mediante patrón Adapter:** El agente del Lab 10 consume el servidor mediante `HerramientasMCP` sin modificar su núcleo ReAct ni su validador de contrato[cite: 13].

## 3. Alternativas Descartadas
* **Mantener *function calling* embebido en el agente (Lab 10):** Descartado porque obliga a reescribir las herramientas para cada IDE o cliente externo (problema $N \times M$)[cite: 3, 20].
* **Exponer una API REST directa sin contrato MCP:** Descartada porque requiere documentación ad-hoc, carece de descubrimiento estandarizado (`tools/list`, `resources/list`), anotaciones de riesgo (`readOnlyHint`) y separación nativa entre herramientas, recursos y prompts[cite: 5, 20].

## 4. Consecuencias
* **Positivas:** Interoperabilidad inmediata con múltiples hosts reales y con el agente propio ($N + M$), pruebas de contrato automatizadas en CI/CD sin depender de LLMs y trazabilidad completa en JSON-RPC 2.0[cite: 3, 11, 12].
* **Negativas / Compromisos:** Cada herramienta conectada añade ~100 tokens por turno al contexto del modelo, lo que exige mantener descripciones concisas y auditar cualquier servidor de terceros antes de conectarlo[cite: 7, 15, 19].
