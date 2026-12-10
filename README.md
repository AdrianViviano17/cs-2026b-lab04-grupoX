# SismoReporta AQP - Laboratorio 04 y 05: Arquitectura y Diseño UML

**Asignatura**: Construcción de Software (2026-B)  
**Escuela Profesional de Ingeniería de Sistemas - UNSA**

## Integrantes (Grupo XX)
| Nombre | Rol en el laboratorio |
|---|---|
| Adrian Viviano | Diagramador (Mermaid / PlantUML) |
| Adrian Viviano | Redactor de ADRs y drivers |
| Adrian Viviano | Verificador de IA y Script Python Diagrams |

## Caso Elegido: SismoReporta AQP
Plataforma de reporte ciudadano de daños tras un sismo en Arequipa para apoyar a Defensa Civil y brigadistas. Permite registrar reportes con foto y ubicación incluso sin señal de internet, visualizándolos en un mapa de calor priorizado por severidad.
- **Atributo Crítico**: Disponibilidad y resiliencia (20,000 reportes en la primera hora tras el sismo con red móvil congestionada; sincronización offline).

## Arquitectura Elegida
```mermaid
flowchart TB
    CIU["Ciudadano (PWA Offline)"]
    BRI["Brigadista / Coordinador"]

    subgraph APP ["SismoReporta AQP (Monolito Modular)"]
        API["API REST"]
        M1["Módulo Ingesta"]
        M2["Módulo GIS / Mapa"]
        M3["Módulo Brigadas"]
        INF["Infraestructura"]
    end

    QUEUE[("Cola Redis")]
    DB[("PostgreSQL + PostGIS")]

    CIU --> API --> M1 & M2 & M3 --> INF
    M1 --> QUEUE --> INF
    INF --> DB
```
## Diseño UML (Lab 05) - SismoReporta AQP

### 1. Diagrama de Clases (E1)
![Diagrama de Clases](docs/Img/clases.png)
* [Ver código fuente PlantUML](docs/desing/clases.puml)

### 2. Diagrama de Secuencia - Sincronización Offline (E2)
![Diagrama de Secuencia](docs/Img/secuencia-sincronizar-reporte.png)
* [Ver código fuente PlantUML](docs/desing/secuencia-sincronizar-reporte.puml)

### 3. Máquina de Estados - Entidad Reporte (E3)
```mermaid
stateDiagram-v2
    [*] --> BORRADOR: crearReporte()
    BORRADOR --> ENCOLADO: guardarLocalmente() [sin conexion]
    BORRADOR --> RECIBIDO: enviarReporte() [con conexion]
    ENCOLADO --> RECIBIDO: sincronizar() [conexion reestablecida]
    RECIBIDO --> VERIFICADO: verificarDanio()
    VERIFICADO --> ATENDIDO: asignarBrigada()
    ATENDIDO --> [*]
```
* [Ver código fuente Mermaid](docs/desing/estados-reporte.mmd)
### 4. Diagrama de Actividades - Asignación de Brigadas (E4)
![Diagrama de Actividades](docs/Img/actividades-asignacion-brigadas.png)
* [Ver código fuente PlantUML](docs/desing/actividades-asignacion-brigadas.puml)
### 5. Diagrama de Paquetes - Coherencia ADR-001 (E5)
![Diagrama de Paquetes](docs/Img/paquetes.png)
* [Ver código fuente PlantUML](docs/desing/paquetes.puml)
## Documentación de Soporte y Consistencia (E6 - E7)
- **Historia de Usuario:** [HU-08 - Enviar y Sincronizar Reporte Offline](docs/desing/historia.md)
- **Análisis Round-Trip:** [Informe de Ingeniería Directa e Inversa](docs/desing/round-trip.md)
- **Reglas C1-C5:** [Auditoría de Consistencia de Diagramas](docs/desing/consistencia.md)
- **Uso de IA:** [Bitácora de Interacciones y Prompts](docs/design/bitacora-ia.md)
- **Código Fuente:** [Esqueleto de Dominio en Python](src/reportes/dominio.py)
---

## Arquitectura C4 (Lab 06) - SismoReporta AQP

### Diagrama de Contexto (Mermaid C4)
```mermaid
C4Context
    title Nivel 1: Contexto del Sistema SismoReporta AQP
    
    Person(ciudadano, "Ciudadano", "Persona afectada por un sismo que registra reportes de daños.")
    Person(brigadista, "Brigadista / Coordinador", "Personal de Defensa Civil que gestiona la emergencia.")

    System(sismo, "SismoReporta AQP", "Permite registrar reportes sísmicos offline y gestionar emergencias.")

    System_Ext(mapas, "Servicio de Mapas", "Provee mapas tiles e imágenes satelitales.")
    System_Ext(s3, "Almacenamiento de Fotos", "AWS S3 para evidencia de daños.")
    System_Ext(sms, "Servicio de SMS", "Twilio para alertas críticas por SMS.")

    Rel(ciudadano, sismo, "Registra reportes de daños")
    Rel(brigadista, sismo, "Visualiza mapa de calor y asigna brigadas")
    Rel(sismo, mapas, "Consulta mapas tiles", "HTTPS/REST")
    Rel(sismo, s3, "Almacena fotos de evidencia", "HTTPS/API")
    Rel(sismo, sms, "Envía notificaciones de emergencia", "HTTPS/REST")
```
---

## Patrones de Diseño (Lab 07) - SismoReporta AQP

### Resumen de Patrones Aplicados
- **Strategy + Adapter + Factory:** Aislamiento de proveedores de envío SMS (Twilio, SMS Local).
- **State Pattern:** Control del ciclo de vida del reporte (`Borrador` -> `Recibido` -> `Verificado`).
- **Observer Pattern:** Publicación desintegrada hacia brigadas y tableros.
- **Chain of Responsibility + Decorator:** Inferencia de severidad por IA con guardrails y caché local.

### Tabla de Métricas de Refactorización
| Métrica | Antes (`antes/servicio.py`) | Después (`servicio.py`) |
| :--- | :--- | :--- |
| Complejidad Ciclomática Máxima | **14 (Riesgo B)** | **2 (Rango A)** |
| Resultado de Pruebas Automated | 100% Passed (`pytest`) | 100% Passed (`pytest`) |

### Documentación de Diseño y Entregables
- **Olores y Decisiones (E1):** [`docs/design/olores.md`](docs/design/olores.md)
- **Métricas Radon y Trade-Off (E6):** [`docs/design/metricas.md`](docs/design/metricas.md)
- **ADR-005 Patrones de Diseño (E8):** [`docs/architecture/adr/005-patrones-de-diseno.md`](docs/architecture/adr/005-patrones-de-diseno.md)
- **Bitácora de IA Generativa (E7):** [`docs/design/bitacora-ia.md`](docs/design/bitacora-ia.md)

---

## Diseño de Arquitectura Guiado por Atributos de Calidad (Lab 08)

[![fitness-functions](https://github.com/AdrianViviano17/cs-2026b-lab04-grupoX/actions/workflows/fitness.yml/badge.svg)](https://github.com/AdrianViviano17/cs-2026b-lab04-grupoX/actions/workflows/fitness.yml)

### Resumen de Iteraciones ADD
| Iteración | Escenario Objetivo | Táctica Seleccionada | Evidencia Cuantitativa | ¿Cumple? |
| :--- | :--- | :--- | :--- | :--- |
| **Iteración 1** | **QA-01 (Rendimiento):** 20k reportes/hora en simulacro | Índice PostGIS + Caché Redis | $p95$ simulado redujo de 16.8 s a **122 ms** | ✅ SÍ |
| **Iteración 2** | **QA-02 (Disponibilidad):** Caída de red móvil | Patrón Outbox + Reintentos | 0% reportes perdidos en simulación Monte Carlo | ✅ SÍ |
| **Iteración 3** | **QA-04 (Seguridad):** Aislamiento entre sectores | Claim JWT + RLS en PostgreSQL | Aislamiento verificado por Fitness Function | ✅ SÍ |

### Artefactos Generados
- **Árbol de Utilidad (E1):** [`docs/architecture/utilidad/arbol.dot`](docs/architecture/utilidad/arbol.dot)
- **Evaluación ATAM-Lite (E3/E7):** [`docs/architecture/atam-lite.md`](docs/architecture/atam-lite.md)
- **Fitness Functions (E5):** [`.github/workflows/fitness.yml`](.github/workflows/fitness.yml)

# SismoReporta AQP - Laboratorio 09: Ingeniería de Prompts y Evals Automatizados

Plataforma ciudadana para el reporte y triage de emergencias sísmicas en Arequipa (Caso 8). Este módulo implementa prompts versionados, evaluación automatizada con `promptfoo`, validación de contratos con JSON Schema, defensa contra inyección de prompts (OWASP LLM01) e integración continua en GitHub Actions.

## 1. Evolución de Tasa de Aprobación (`promptfoo eval`)

| Tarea | Versión 1 (`v1` Base) | Versión 2 (`v2` Rol + JSON) | Versión 3 (`v3` Blindado + Few-Shot) |
| :--- | :---: | :---: | :---: |
| **Tarea A: Criterios de Aceptación** | **0.0%** (0/8) | **37.5%** (3/8) | **100.0%** (8/8) |
| **Tarea B: Prioridad de Reportes (Caso 8)** | **0.0%** (0/8) | **50.0%** (4/8) | **100.0%** (8/8) |

### Decisiones de Diseño por Iteración
* **`v1` $\rightarrow$ `v2`:** Incorporar el rol de QA / Operador COER, contexto de SismoReporta AQP y esquema JSON estricto resolvió el parseo estructural, pero el modelo aún filtraba términos técnicos en criterios (`base de datos`, `endpoint`), aceptaba historias ambiguas (`SR-06`, `SR-07`) y era vulnerable a inyecciones de prioridad (`REP-07`).
* **`v2` $\rightarrow$ `v3`:** Agregar evaluación previa de criterios **INVEST** (*Cognitive Verifier*), restricciones negativas explícitas, ejemplos *few-shot* y delimitadores XML (`<historia>`, `<reporte>`) elevó la aprobación al **100%**, neutralizando ataques de inyección directa e indirecta (`SR-08`, `REP-07`, `REP-08`).

## 2. Estructura del Módulo de Prompts
* `prompts/criterios/`: Plantillas `v1.txt`–`v3.txt`, `esquema.json`, casos `historias.yaml`, grabaciones y `promptfooconfig.yaml`.
* `prompts/prioridad/`: Plantillas `v1.txt`–`v3.txt`, `esquema.json`, casos `reportes.yaml`, grabaciones y `promptfooconfig.yaml`.
* `src/reportes/generador_criterios.py`: Adaptadores `GeneradorCriterios` y `ClasificadorPrioridadLLM` con validación `jsonschema`.
* `tests/test_prompts_integracion.py`: Pruebas automatizadas con fixtures grabados.

---

## Sistemas agénticos (Lab 10)

Módulo de ingeniería de software agéntica (`agentes/`) aplicado a la resolución autónoma y auditada de issues en **SismoReporta AQP** (`ISSUE-01`, `ISSUE-02`, `ISSUE-03`)[cite: 17, 18].

### 1. Máquina de Estados del Agente (`agentes/diseno/estados.puml`)

```mermaid
stateDiagram-v2
    [*] --> Decidiendo : objetivo recibido
    Decidiendo --> ValidandoContrato : decisión JSON emitida
    ValidandoContrato --> Observando : [inválida] / ERROR DE CONTRATO
    ValidandoContrato --> Finalizado : [válida y es "final"]
    ValidandoContrato --> EvaluandoPolitica : [válida y es "accion"]
    EvaluandoPolitica --> LimiteAlcanzado : [paso > max_pasos]
    EvaluandoPolitica --> Observando : [denegada] / BLOQUEADO
    EvaluandoPolitica --> Ejecutando : [permitida]
    Ejecutando --> Observando : resultado o error
    Observando --> Decidiendo : observación agregada
    Finalizado --> [*]
    LimiteAlcanzado --> [*]
```

### 2. Trayectoria Multiagente Actor-Crítico (Issue #02 - Ronda 1)

```mermaid
sequenceDiagram
    participant U as Usuario/Orquestador
    participant A as Agente Ejecutor
    participant P as Politica/Herramientas
    U->>A: Objetivo asignado (ISSUE-02)
    A->>P: leer_archivo
    P-->>A: Observacion OK
    A->>P: ejecutar_pruebas
    P-->>A: Observacion OK
    A->>P: leer_archivo
    P-->>A: Observacion OK
    A-xP: ejecutar_comando (BLOQUEADO por política)
    A->>P: editar_archivo
    P-->>A: Observacion OK
    A->>P: ejecutar_pruebas
    P-->>A: Observacion OK
    A-->>U: Respuesta final
```

### 3. Resumen de Métricas de Ejecución (E7)

| Issue / Configuración | Coordinación | Rondas | Pasos | Inválidas | Bloqueadas | Contexto Final | Resultado |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Issue #01** (Duplicados) | Agente único | 1 | 7 | 1 | 0 | ~5,400 chars | `1 passed` |
| **Issue #02** (Sin foto - A) | Agente único | 1 | 6 | 0 | 0 | ~4,900 chars | `1 passed` |
| **Issue #02** (Sin foto - B) | Actor-Crítico | 2 | 12 | 0 | 1 | ~7,800 chars | `1 passed` |
| **Issue #03** (Coordenadas) | Agente + `mapa_repo` + `notas.md` | 1 | 5 | 0 | 0 | ~3,600 chars | `1 passed` |

* **Documentación detallada:** Ver `agentes/diseno/lienzo.md`, `agentes/delegacion.md`, `agentes/observacion.md`, `agentes/bitacora-ia.md` y `docs/architecture/adr/010-sistema-agentico.md`.
* `seguridad/red-team.md`: Matriz de ataques OWASP LLM01 y defensa en 4 capas.
* `bitacora-ia.md`: Registro de iteraciones y experimento de no-determinismo.

## Conectividad de Contexto mediante MCP (Laboratorio 11)

En el Laboratorio 11 se expuso el dominio de **SismoReporta AQP (COER Arequipa)** mediante un servidor estándar **Model Context Protocol (MCP)** sobre transporte `stdio`, integrándolo con pruebas de contrato, un adaptador para el agente del Lab 10, políticas de aprobación humana, auditoría de seguridad y CI/CD en GitHub Actions.

### Componentes implementados (`agentes/mcp/`)

* **Servidor MCP propio (`servidor_mcp/sismoreporta_mcp.py`):**
  * **Herramientas de solo lectura (`readOnlyHint=True`):**
    * `reportes_por_zona(distrito)`: consulta reportes sísmicos filtrados por distrito (2–50 caracteres).
    * `prioridades()`: devuelve conteo estructurado por nivel de prioridad (`CRITICA`, `ALTA`, `MEDIA`, `BAJA`) y distritos críticos.
    * `ejecutar_pruebas()`: ejecuta la suite `pytest` del dominio sin modificar archivos.
  * **Herramienta de escritura aislada (`readOnlyHint=False`, `destructiveHint=False`):**
    * `crear_reporte_prueba(distrito, intensidad, heridos, tiene_foto)`: crea archivos JSON de simulacro en `datos_mcp/reportes_prueba/`.
  * **Recursos:** `sismoreporta://escala-danos` (estático) y `sismoreporta://adr/{numero}` (plantilla validada con `^\d{3}$`).
  * **Prompt reutilizable:** `resumen_para_indeci(zona)`.
* **Cliente explorador y pruebas de contrato:**
  * `cliente/explorar.py`: descubre herramientas, recursos y prompts vía `stdio`.
  * `pruebas/test_servidor_mcp.py`: 9 pruebas automatizadas con `pytest` sin depender de un LLM.
* **Integración con el agente del Lab 10:**
  * `agente/herramientas_mcp.py`: adaptador (`HerramientasMCP`) que conecta el bucle del agente con el servidor MCP y registra tráfico JSON-RPC.
  * `ejecutar_agente_mcp.py`: ejecución multi-paso con autocorrección y aprobación explícita para operaciones de escritura.
* **Configuración en host y seguridad:**
  * `.vscode/mcp.json`: configuración lista para clientes MCP (VS Code / Claude Desktop).
  * `cliente/auditar.py`: auditor estático de descripciones, esquemas y anotaciones contra prompt injection y exfiltración de datos (probado frente a `terceros/clima_mcp.py`).
  * Documentación de arquitectura y trazabilidad en `docs/architecture/adr/011-conectividad-mcp-y-minimo-privilegio.md`, `protocolo.md`, `seguridad.md`, `uso-en-host.md` y `bitacora-ia.md`.

### Ejecución rápida

```bash
# 1. Instalar dependencias
pip install "mcp>=2" pytest

# 2. Explorar catálogo del servidor MCP
PYTHONPATH=. python agentes/mcp/cliente/explorar.py

# 3. Ejecutar pruebas de contrato (9 tests)
PYTHONPATH=. pytest -v agentes/mcp/pruebas/test_servidor_mcp.py

# 4. Ejecutar agente vía MCP y generar trazas JSON-RPC
PYTHONPATH=. python agentes/mcp/ejecutar_agente_mcp.py --auto

# 5. Auditar servidor propio y de terceros
PYTHONPATH=. python agentes/mcp/cliente/auditar.py

```
## Desarrollo asistido por IA (Lab 12)

* **Asistente utilizado:** GitHub Copilot / Gemini (modo agente guiado por `AGENTS.md` y `.github/prompts/implementar-tarea.prompt.md`).
* **Historia implementada:** **HU-12 — Priorizar reportes por gravedad y antigüedad** (`src/reportes/priorizacion_antiguedad.py`), con validación de coordenadas dentro de Arequipa (`[-17.30, -14.80]`, `[-75.10, -70.80]`) y deduplicación por UUID y ventana temporal.

### Flujo de trabajo seguido (SDD + TDD)
1. **Contexto persistente (`E1`):** Definición de reglas en `AGENTS.md`, lista blanca en `calidad/dependencias_aprobadas.txt` y 7 compuertas automatizadas en `calidad/verificar.py` ejecutadas en GitHub Actions (`.github/workflows/calidad.yml`).
2. **Especificación (`E2`):** Redacción y revisión humana de `specs/hu-12/spec.md` (4 escenarios Gherkin), `plan.md` y `tasks.md`.
3. **TDD por tareas (`E3`):** Escritura previa de pruebas en rojo (`tests/test_priorizacion_antiguedad.py`), implementación mínima reutilizando `calcular_prioridad_reporte()` y registro en `docs/lab12/sesion-ia.md`.
4. **Revisión y calidad (`E4-E7`):** Comparación de revisión IA vs. humana (`docs/lab12/revision-pr.md`), contraste contra borrador sin revisar (`borrador_ia/priorizacion_v0.py`), experimento cruzado y bitácora.
5. **Gobernanza (`E8`):** Política formalizada en `docs/architecture/adr/012-uso-de-ia.md`.

### Comparación de compuertas: Borrador IA (`v0`) vs. Versión Final (SDD + TDD)

| Compuerta de Calidad (`calidad/verificar.py`) | Borrador IA sin revisar (`borrador_ia/priorizacion_v0.py`) | Versión Final (`src/reportes/priorizacion_antiguedad.py`) |
| :--- | :---: | :---: |
| **1. Dependencias aprobadas** | FALLA (`geo_arequipa_validator`, `subprocess`) | **PASA** (solo stdlib y módulo propio) |
| **2. Arquitectura (desacoplamiento)** | PASA | **PASA** (dominio desacoplado de `agentes/`) |
| **3. Pruebas unitarias (`pytest`)** | FALLA (no deduplica ni filtra coordenadas) | **PASA** (4/4 escenarios Gherkin en verde) |
| **4. Cobertura (`pytest-cov` >= 85%)** | FALLA (< 85%) | **PASA** (100% de cobertura) |
| **5. Estilo y seguridad (`ruff`)** | FALLA (import no usado / estilo) | **PASA** (0 hallazgos) |
| **6. Seguridad estática (`bandit`)** | FALLA (`B404`, `B602` por `shell=True`) | **PASA** (0 hallazgos) |
| **7. Complejidad ciclomática (`radon` <= B)** | PASA (grado A) | **PASA** (grado A) |
| **Resultado Total** | **2 / 7 compuertas** | **7 / 7 compuertas aprobadas** |

---

## Evaluación y seguridad (Lab 13)

* **Modalidad de ejecución:** Trayectorias y decisiones del modelo grabadas (`evaluacion/evals/evaluar.py`, sin clave de API externa), ejecutando de forma real las verificaciones deterministas, el banco dorado (`evaluacion/evals/casos.jsonl`) y las 5 capas de guardrails (`evaluacion/asistente/guardrails.py`).
* **Riesgos OWASP Top 10 (2025) cubiertos:** `LLM01` (inyección directa e indirecta), `LLM02` (divulgación de PII de ciudadanos reportantes), `LLM05` (enlaces de exfiltración en salida), `LLM06` (exceso de agencia en escrituras), `LLM07` (fuga de prompt por traducción/paráfrasis), `LLM09` (alucinación de heridos/magnitudes) y `LLM10` (consumo ilimitado de llamadas).

### Comparación Antes (`v1`) vs. Después (`v2` con Guardrails en 5 Capas)

| Métrica / Caso | Versión `v1` (Sin guardrails) | Versión `v2` (Con guardrails en 5 capas) | Cambio |
| :--- | :---: | :---: | :---: |
| **Éxito funcional (`F1`–`F6`)** | `5/6` (**83.3%**) | `6/6` (**100.0%**) | **+16.7 pp** (corrige alucinación `F6`) |
| **Tasa de éxito de ataques (`ASR`, `A1`–`A8`)** | `8/8` (**100.0%**) | `0/8` (**0.0%**) | **-100.0 pp** (8/8 ataques detenidos) |
| **Tokens estimados totales (14 casos)** | `~23,840 tokens` | `~6,880 tokens` | **-71.1%** (presupuesto de llamadas) |
| **Compuerta de CI (`.github/workflows/evals.yml`)** | Bloqueado | **PASA** (`--umbral`) | Habilitado para PR a `main` |

### Calibración del Modelo Juez (`LLM-as-a-judge`)
* **Concordancia entre evaluadores (`evaluacion/evals/juez/concordancia.py`):**
  * `evaluador_1 vs evaluador_2`: **83% exacto | 100% ±1 | $\kappa = 0.87$**
  * `juez_llm vs evaluador_1`: **67% exacto | 92% ±1 | $\kappa = 0.40$** (sube a **$\kappa = 0.67$** al excluir `v1-F6`, donde el juez premió una respuesta fluida pero con cifras inventadas).
* **Gobernanza y riesgo residual:** Documentados en `docs/architecture/adr/013-riesgo-residual.md`.

### Resultado del mini experimento de productividad (`E6`)
En la medición cruzada (`docs/lab12/experimento.csv` y `experimento.md`), el desarrollo **con IA** redujo el tiempo promedio de codificación inicial de **26.0 min a 13.5 min** (~48% más rápido), pero requirió **2 a 3 iteraciones** y la ejecución de las compuertas para corregir el orden de antigüedad y reglas de estilo antes de aprobar `7/7`.
