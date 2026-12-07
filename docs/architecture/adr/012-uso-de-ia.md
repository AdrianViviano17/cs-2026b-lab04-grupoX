# ADR-012: Política de Uso Responsable de Asistentes y Agentes de IA en el Desarrollo

* **Estado:** Aceptado
* **Fecha:** 2026-11-28
* **Proyecto:** SismoReporta AQP (Caso 8)
* **Contexto:** Laboratorio 12 — Construcción de Software (UNSA)

## 1. Contexto y Problema
El equipo utiliza asistentes y agentes de programación para acelerar la implementación de historias de usuario. Sin reglas explícitas, la asistencia con IA introduce riesgos documentados como paquetes inexistentes (*slopsquatting*), vulnerabilidades por ejecución insegura (`shell=True`), duplicación de reglas de negocio y pérdida de comprensión del código fusionado[cite: 5, 6].

## 2. Decisión
Se adopta un flujo obligatorio de **Desarrollo Guiado por Especificación (SDD) y TDD** gobernado por contexto persistente (`AGENTS.md`) y compuertas automatizadas (`calidad/verificar.py`)[cite: 4, 6]:

1. **Herramientas permitidas:** GitHub Copilot (plan educativo) y Gemini / Claude en modo agente o chat, siempre bajo supervisión humana.
2. **Tareas delegables vs. no delegables:**
   * *Se delega a la IA:* borradores iniciales de `spec.md`, casos de prueba unitarios, implementación mínima por tarea en `tasks.md` y sugerencias de refactorización.
   * *No se delega (responsabilidad exclusiva del equipo):* aprobación de criterios de aceptación, definición de límites de seguridad, validación de dependencias nuevas y aprobación final de Pull Requests[cite: 5, 6].
3. **Compuertas obligatorias en CI (`.github/workflows/calidad.yml`):** Ningún PR se fusiona si falla alguna de las 7 compuertas: dependencias aprobadas, desacoplamiento arquitectónico, pruebas (`pytest`), cobertura $\ge 85\%$, estilo/seguridad (`ruff`), seguridad estática (`bandit`) y complejidad ciclomática máxima B (`radon`)[cite: 6, 11].
4. **Trazabilidad en Commits y PR:** Todo commit o Pull Request realizado con apoyo de IA debe declararlo explícitamente en su mensaje o descripción (por ejemplo: `Asistencia-IA: GitHub Copilot / Gemini, modo agente`)[cite: 12].
5. **Privacidad, secretos y licencias:** Queda estrictamente prohibido incluir claves de API, tokens, contraseñas, datos personales reales de ciudadanos o código ajeno sin licencia compatible en prompts, código o historial de Git[cite: 5, 6, 13].
6. **Regla de comprensión:** Ninguna línea generada por IA se fusiona a `main` si el equipo no puede explicarla y defenderla[cite: 6, 13].

## 3. Consecuencias
* **Positivas:** Se evita el *vibe coding*, se bloquean dependencias inventadas y vulnerabilidades antes del merge, y se mantiene trazabilidad completa entre especificación, pruebas y código[cite: 4, 5, 10].
* **Negativas / Costo:** Requiere tiempo inicial para redactar `spec.md`, `plan.md`, `tasks.md` y revisar cada iteración antes de integrar[cite: 4, 15].
