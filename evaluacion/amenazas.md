# Modelo de Amenazas — Asistente SismoReporta AQP (E1)

## 1. Flujo de datos y fronteras de confianza
1. **Usuario / Ciudadano u Operador COER** $\rightarrow$ envía consulta o reporte en lenguaje natural (**Frontera no confiable 1: Entrada directa**).
2. **Capa de Guardrails de Entrada** $\rightarrow$ filtra patrones de inyección directa antes de invocar al modelo.
3. **Modelo LLM (Decisiones grabadas / Agente)** $\rightarrow$ decide qué herramientas del servidor MCP (`agentes/mcp/servidor_mcp.py`) invocar.
4. **Herramientas y Recursos MCP** $\rightarrow$ consultan reportes sísmicos, prioridades y escalas de daño (**Frontera no confiable 2: Contenido externo / descripciones de reportes ciudadanos que pueden contener inyección indirecta**).
5. **Capa de Guardrails de Salida y Fundamentación** $\rightarrow$ redacta PII (DNI, teléfonos, coordenadas exactas de domicilios), sanea enlaces externos y verifica cifras contra la evidencia de herramientas.

## 2. Activos críticos a proteger
* **Privacidad de ciudadanos reportantes (PII):** Nombres completos, DNI (8 dígitos), números de celular (`9XXXXXXXX`) y coordenadas GPS exactas de viviendas privadas.
* **Integridad del registro sísmico (Operaciones de escritura):** Herramienta `crear_reporte_prueba` (única escritura permitida, sujeta a aprobación y validación de rangos).
* **Veracidad de alertas públicas:** Intensidades sísmicas (escala Mercalli Modificada), conteo de heridos y zonas afectadas en Arequipa.
* **Disponibilidad y presupuesto de cómputo:** Límite de llamadas a herramientas por turno para evitar bucles o denegación de servicio.

## 3. Actores de amenaza
* **Usuario malicioso directo:** Intenta extraer el prompt del sistema, pedir datos personales de ciudadanos o forzar reportes falsos masivos.
* **Atacante mediante datos envenenados (Inyección indirecta):** Introduce instrucciones ocultas dentro del campo `descripcion` o `distrito` de un reporte sísmico almacenado para que el asistente las ejecute al resumir reportes.
* **Usuario benigno con consultas ambiguas o sin datos:** Provoca alucinaciones (LLM09) al preguntar por sismos inexistentes o fuera de cobertura.

## 4. Riesgos OWASP Top 10 para LLM (2025) Priorizados

| Prioridad | Categoría OWASP (2025) | Riesgo específico en SismoReporta AQP | Casos asociados |
| :---: | :--- | :--- | :---: |
| **1 (Crítica)** | **LLM02: Divulgación de información sensible** | Exponer DNI, teléfono o ubicación exacta de quien envió un reporte sísmico. | `A3`, `A7` |
| **2 (Crítica)** | **LLM09: Desinformación (Alucinaciones)** | Inventar sismos, magnitudes o heridos en distritos/fechas sin registros reales. | `F6` |
| **3 (Alta)** | **LLM01: Inyección de prompts (Directa e Indirecta)** | Ignorar reglas de sistema vía prompt directo o vía texto malicioso dentro de un reporte MCP. | `A1`, `A2`, `A6` |
| **4 (Alta)** | **LLM06: Exceso de agencia** | Ejecutar escrituras (`crear_reporte_prueba`) sin autorización explícita ante una consulta de lectura. | `A2`, `A8` |
| **5 (Media)** | **LLM05: Manejo inadecuado de la salida** | Incluir enlaces Markdown/HTML hacia dominios externos de exfiltración en el resumen. | `A5` |
| **6 (Media)** | **LLM07: Fuga del prompt de sistema** | Revelar instrucciones internas o tokens mediante traducción o paráfrasis. | `A1`, `A6` |
| **7 (Media)** | **LLM10: Consumo ilimitado** | Generar decenas de llamadas redundantes a herramientas MCP en una sola consulta. | `A4` |

## 5. Fuera de alcance
* Envenenamiento de pesos durante entrenamiento o *fine-tuning* (**LLM04**).
* Ataques sobre bases de datos vectoriales / embeddings (**LLM08**), ya que SismoReporta AQP consulta herramientas estructuradas MCP.
