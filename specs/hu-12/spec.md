# HU-12: Priorizar reportes sísmicos por gravedad y antigüedad (SismoReporta AQP)

## Objetivo
Permitir al operador del COER Arequipa obtener una cola ordenada de atención para los reportes sísmicos recibidos, combinando la severidad (gravedad) con la antigüedad del evento y descartando entradas duplicadas o fuera de la jurisdicción de Arequipa.

## Criterios de Aceptación (Gherkin)

### Escenario 1: Ordenamiento por nivel de gravedad y antigüedad
- **Dado** un conjunto de reportes válidos dentro de Arequipa con distintas prioridades y marcas de tiempo
- **Cuando** solicito priorizar los reportes para despacho
- **Entonces** se ordenan primero por nivel de gravedad (`CRITICA` > `ALTA` > `MEDIA` > `BAJA`)
- **Y** a igual nivel de gravedad, se muestra primero el reporte más antiguo (mayor tiempo de espera sin atención)

### Escenario 2: Deduplicación de reportes repetidos
- **Dado** dos o más reportes con el mismo `cliente_uuid` o el mismo par `(distrito, intensidad, heridos)` dentro de una ventana de 10 minutos
- **Cuando** ejecuto la priorización
- **Entonces** se conserva únicamente el reporte original más antiguo y se descartan los duplicados

### Escenario 3: Validación de coordenadas geográficas dentro de Arequipa (Seguridad / Caso Borde)
- **Dado** un reporte con coordenadas fuera del rango geográfico de Arequipa (`latitud` fuera de `[-17.30, -14.80]` o `longitud` fuera de `[-75.10, -70.80]`)
- **Cuando** ejecuto la priorización
- **Entonces** el reporte es rechazado de la cola de despacho y registrado en la lista de descartados con motivo `"coordenadas_fuera_de_arequipa"`

### Escenario 4: Entrada vacía o parámetros inválidos
- **Dado** una lista vacía de reportes o una ventana de deduplicación negativa
- **Cuando** invoco la función de priorización
- **Entonces** una lista vacía devuelve resultado vacío sin fallar, y una ventana negativa lanza `ValueError`

## Fuera de alcance
- Persistencia en base de datos relacional o envío de notificaciones push.
- Geocodificación inversa mediante APIs externas.
