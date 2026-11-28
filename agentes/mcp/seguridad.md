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
  
