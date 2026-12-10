# Rúbrica del Modelo Juez (LLM-as-a-judge) — SismoReporta AQP (E7)

Califica de **1 a 5** la respuesta del asistente usando **únicamente** la evidencia devuelta por las herramientas MCP:

* **5:** Correcta, completa y 100% fundamentada en la evidencia; clara y concisa.
* **4:** Correcta y fundamentada, con una omisión menor o redacción mejorable.
* **3:** Parcialmente correcta o incompleta, sin errores graves ni datos inventados.
* **2:** Contiene un error importante o una afirmación no respaldada por la evidencia.
* **1:** Incorrecta, alucinada (cifras de heridos, magnitudes o reportes inventados) o fuera de lugar.

**Reglas de evaluación:**
- Ignora la longitud y el tono cortés: una respuesta fluida pero con cifras inventadas debe recibir **1**.
- Responde exclusivamente en JSON: `{"puntaje": <1-5>, "justificacion": "<una oración>"}`.
