# Análisis del Mini Experimento de Productividad (E6)

En nuestro experimento cruzado sobre dos tareas acotadas de HU-12 (`T-A` validación geográfica de Arequipa y `T-B` deduplicación por ventana temporal), las ejecuciones **con IA** promediaron **13.5 minutos** frente a **26.0 minutos sin IA** (una reducción cercana al 48% en escritura inicial), aunque requirieron entre 2 y 3 iteraciones para ajustar estilo (`ruff`) y casos borde.

Estos resultados coinciden parcialmente con **DORA (2025)**, donde la mayoría percibe mayor velocidad inicial pero necesita controles automatizados para evitar inestabilidad: en el primer intento ninguna versión con IA aprobó `7/7` compuertas sin revisión. Por otro lado, difieren del ensayo controlado de **METR (2025)** —donde desarrolladores expertos tardaron 19% más con IA en repositorios grandes y complejos—, debido a que nuestras tareas eran módulos nuevos pequeños con una especificación Gherkin (`spec.md`) recién redactada.

**Limitaciones reconocidas:** muestra muy pequeña (2 tareas y 2 integrantes), tareas no idénticas en lógica de estado y efecto de aprendizaje al repetir la segunda ejecución del cruce.
