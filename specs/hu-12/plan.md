# Plan Técnico HU-12

- **Módulo nuevo:** `src/reportes/priorizacion_antiguedad.py` dentro de la capa de dominio `src/reportes/` (sin importar `agentes/` ni `borrador_ia/`).
- **Reutilización:** Usar `calcular_prioridad_reporte(intensidad, heridos, tiene_foto)` de `src/reportes/servicio_sismos.py` para garantizar que la regla de gravedad no se duplique.
- **Estructura de datos:** Definir `ReporteConTiempo` (dataclass) y `ResultadoPriorizacion` (TypedDict con `cola_atencion` y `descartados`).
- **Validación geográfica Arequipa:** Constantes `LAT_MIN, LAT_MAX = -17.30, -14.80` y `LON_MIN, LON_MAX = -75.10, -70.80`.
- **Deduplicación:** Filtrar por `cliente_uuid` ya visto o por huella `(distrito.lower().strip(), intensidad, heridos)` dentro de `ventana_dedup_minutos` (por defecto 10 min).
- **Dependencias:** Solo biblioteca estándar (`dataclasses`, `datetime`, `typing`) + `src.reportes.servicio_sismos`. Complejidad máxima grado B en `radon`.
