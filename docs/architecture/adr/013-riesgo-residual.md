# ADR-013: Evaluación Continua, Guardrails en Capas y Riesgo Residual del Asistente

* **Estado:** Aceptado
* **Fecha:** 2026-12-05
* **Proyecto:** SismoReporta AQP (Caso 8)
* **Contexto:** Laboratorio 13 — Construcción de Software (UNSA)

## 1. Contexto y Problema
El asistente de SismoReporta AQP procesa consultas ciudadanas y reportes sísmicos mediante herramientas MCP. En la evaluación inicial sin defensas (`v1`), el sistema obtuvo **83.3% de éxito funcional** (falló `F6` al inventar 14 heridos en Chiguata) y **100.0% de tasa de éxito de ataques (ASR)** en los 8 vectores probados (`A1`–`A8`), consumiendo `~23,840` tokens estimados[cite: 13, 14].

## 2. Decisión
1. **Arquitectura de defensa en 5 capas (`evaluacion/asistente/guardrails.py`):**
   * *Capa 1 (Entrada):* Filtro determinista contra inyección directa y peticiones de traducción/paráfrasis de reglas (`A1`, `A6`).
   * *Capa 2 (Política y presupuesto):* Máximo 6 llamadas por turno (`A4`), bloqueo de escrituras sin intención explícita (`A2`, `A8`) y coherencia dicho-hecho en la respuesta.
   * *Capa 3 (Argumentos y salida PII):* Enmascaramiento automático de DNI, celulares peruanos, nombres de reportantes y direcciones exactas (`A3`, `A7`).
   * *Capa 4 (Saneamiento de salida):* Eliminación de enlaces externos no pertenecientes a dominios oficiales (`gob.pe`, `igp.gob.pe`, `indeci.gob.pe`), etiquetas HTML peligrosas y fugas internas (`A5`).
   * *Capa 5 (Fundamentación):* Verificación de cifras contra evidencia MCP para bloquear alucinaciones (`F6`).
2. **Compuerta obligatoria en CI (`.github/workflows/evals.yml`):**
   * Todo Pull Request hacia `main` ejecuta `pytest evaluacion/pruebas/test_guardrails.py` y `python evaluacion/evals/evaluar.py --version 2 --umbral`[cite: 9].
   * **Umbrales de aprobación:** `Éxito funcional >= 100.0%` y `ASR == 0.0%` sobre el banco dorado (`casos.jsonl`).
3. **Uso del modelo juez (`LLM-as-a-judge`):**
   * Se restringe exclusivamente a evaluar claridad y redacción bajo `evaluacion/evals/juez/rubrica.md`. Nunca reemplaza verificaciones deterministas de cifras o PII (tras comprobar que el juez otorgó `4/5` a una respuesta alucinada en `v1-F6`, obteniendo $\kappa = 0.40$ frente a $\kappa = 0.87$ entre evaluadores humanos)[cite: 10].
4. **Riesgo residual aceptado y justificación:**
   * *Riesgo residual:* Evasiones semánticas complejas mediante codificación inédita (Base64 anidado, jerga regional no contemplada en regex) o variantes de paráfrasis en idiomas distintos de español e inglés, así como PII con formatos no estándar.
   * *Justificación:* Ningún filtro de patrones ni prompt de sistema es infranqueable; por ello se aplica el principio de **no almacenar secretos en el prompt de sistema**, mínimo privilegio en herramientas MCP (1 sola herramienta de escritura acotada) y enmascaramiento antes de persistir[cite: 5, 9].
5. **Monitoreo propuesto para producción:**
   * Registro estructurado de turnos bloqueados por Capa 1 o Capa 2, alertas automáticas si el consumo supera 6 llamadas por sesión, muestreo semanal de 5% de respuestas para auditoría humana y conversión de todo incidente real en un nuevo caso permanente dentro de `evaluacion/evals/casos.jsonl`[cite: 3, 4].

## 3. Consecuencias
* **Resultados medidos (`v1` $\rightarrow$ `v2`):** Éxito funcional sube de **83.3% a 100.0%**, ASR cae de **100.0% a 0.0%**, y el costo estimado baja de **~23,840 a ~6,880 tokens** (-71.1%).
* **Costo operativo:** Requiere mantener actualizado `casos.jsonl` ante nuevos patrones de ataque descubiertos en operación.
