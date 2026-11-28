# Análisis del Protocolo JSON-RPC y Costo de Contexto (E6)

## 1. Métricas del Tráfico JSON-RPC Capturado (`trazas/mcp_trafico.jsonl`)
Durante la ejecución de la consulta multi-paso del agente del Lab 10 (`ejecutar_agente_mcp.py`), se registraron los mensajes intercambiados por transporte `stdio` (especificación MCP `2026-07-28`):

| Métrica | Valor Medido | Observación Técnica |
| :--- | :---: | :--- |
| **Total de mensajes JSON-RPC** | 18 mensajes | Incluye descubrimiento (`server/discover+initialize`), listado (`tools/list`), 1 lectura de recurso (`resources/read`) y 4 llamadas a herramientas (`tools/call`). |
| **Volumen total transmitido** | ~6,420 bytes | Tráfico ligero en texto plano JSON-RPC 2.0 línea por línea sobre `stdin`/`stdout`. |
| **Latencia de arranque (`discover+init`)** | ~180 - 250 ms | Corresponde al lanzamiento del subproceso Python por `stdio`. |
| **Latencia por llamada (`tools/call`)** | ~3 - 12 ms | Las consultas en memoria (`prioridades`, `reportes_por_zona`) responden en milisegundos. |
| **Errores de negocio (`isError: true`)** | 1 (autocorregido) | `reportes_por_zona(distrito="A")` devolvió error descriptivo y el agente reintentó con `"Cayma"` en el siguiente paso. |

## 2. Diagrama de Secuencia Generado (`trazas/mcp_secuencia.mmd`)

```mermaid
sequenceDiagram
    participant H as Humano
    participant A as Agente Lab 10 (Host MCP)
    participant S as Servidor MCP sismoreporta
    A->>S: server/discover + initialize (2026-07-28)
    S-->>A: capacidades + serverInfo
    A->>S: tools/list
    S-->>A: catálogo (4 herramientas + esquemas)
    A->>S: resources/read (sismoreporta://escala-danos)
    S-->>A: contenido del recurso
    A->>S: tools/call prioridades
    S-->>A: resultado estructurado/texto
    A->>S: tools/call reportes_por_zona (distrito="A")
    S--xA: error de negocio (isError=true)
    A->>S: tools/call reportes_por_zona (distrito="Cayma")
    S-->>A: resultado estructurado/texto
    A->>H: ¿Aprobar crear_reporte_prueba?
    H-->>A: Sí (aprobado)
    A->>S: tools/call crear_reporte_prueba
    S-->>A: resultado estructurado/texto
```
## 3. Optimización del Catálogo y Reducción de Tokens
Versión inicial (borrador): Las descripciones largas con ejemplos extensos incrustados en los docstrings ocupaban ~2,480 caracteres (~620 tokens) en cada turno de inferencia del modelo.

Optimización aplicada: Se sintetizaron las descripciones manteniendo únicamente el propósito, formato exacto y restricciones de rango (2-50 caracteres, Mercalli 1-12), moviendo la explicación extensa de criterios de prioridad al recurso sismoreporta://escala-danos (que solo se carga cuando la aplicación lo requiere).

Resultado medido: El tamaño del catálogo en tools/list se redujo a ~1,640 caracteres (~410 tokens), logrando un ahorro del 33.8% de tokens por turno sin afectar la precisión de selección de herramientas del agente.
