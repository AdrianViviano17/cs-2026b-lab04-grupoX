# AGENTS.md - SismoReporta AQP (reglas para asistentes y agentes de código)

## Contexto
Monolito modular en Python para gestión de reportes sísmicos del COER Arequipa (ADR-001).
Módulos principales: `src/reportes/` (`servicio_sismos.py`, `priorizacion_antiguedad.py`), `agentes/mcp/`.
Cada historia tiene `specs/<hu>/spec.md`, `plan.md` y `tasks.md`: léelos antes de escribir código.

## Forma de trabajo
1. Una tarea de `tasks.md` a la vez. Primero la prueba en rojo (debe fallar), luego el código mínimo para que pase.
2. Reutiliza funciones y modelos existentes antes de crear nuevos (por ejemplo, `ReporteSismico` y `calcular_prioridad_reporte()` en `src/reportes/servicio_sismos.py`).
3. Explica en el resumen qué cambiaste, por qué y cómo lo verificaste.

## Compuertas de calidad (todas deben pasar)
Ejecutar: `python calidad/verificar.py src/reportes/priorizacion_antiguedad.py tests/test_priorizacion_antiguedad.py`
Verifica:
- Pruebas con `pytest` (100% en verde)
- Cobertura de código >= 85% (`pytest-cov`)
- Estilo y seguridad básica con `ruff` (sin hallazgos)
- Seguridad estática con `bandit` (sin hallazgos)
- Complejidad ciclomática con `radon` (máximo grado B, CC <= 10)
- Dependencias aprobadas (`calidad/dependencias_aprobadas.txt`)
- Arquitectura limpia (sin importaciones prohibidas entre módulos)

## Prohibido
- Agregar dependencias que no estén en `calidad/dependencias_aprobadas.txt`.
- Modificar pruebas existentes para forzar que pasen.
- Usar `shell=True`, `eval`, `exec`, `pickle` o concatenación insegura con entradas externas.
- Incluir claves, tokens o datos personales reales en código, pruebas o prompts.
