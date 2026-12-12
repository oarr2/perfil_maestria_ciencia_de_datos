# Casos ilustrativos de la sección 3.1

Los 21 episodios son guiones ficticios de operación, con fechas convencionales de enero a marzo de 2025. Sus mecanismos se fijaron al escribir los escenarios. No se revisaron tickets reales ni se dedujeron causas de la latencia. Las frecuencias no estiman prevalencia. No se simulan trazas completas ni se ejecutan modelos.

## Reproducir

Desde `perfil_tesis/`, con Python 3.10 o posterior, sin dependencias externas y con las aserciones activadas, ejecutar

```bash
python3 diagnostico/ejemplos.py --check
```

El comando reconstruye en memoria las tres tablas CSV y las filas LaTeX, comprueba marcas temporales, claves, recuentos, denominadores y valores citados y compara los archivos con los guardados. Prueba además listas cortas, empates en la relevancia, dos principales, ausencia de ganancia ideal y las dos listas hipotéticas de E01. Para regenerar los archivos se usa `python3 diagnostico/ejemplos.py` sin opciones. Si se modifica el diseño de los casos hay que revisar los valores de control y la interpretación en el perfil.

Los CSV se leen en UTF-8, separados por comas, con punto decimal. Los tiempos expandidos usan ISO 8601 y UTC−04:00. La celda vacía representa un valor no disponible o que no corresponde.

## Guion de entrada

En [escenarios.csv](escenarios.csv) cada fila es un episodio. Las listas de servicios concatenan códigos sin repetir y no representan una prioridad. G corresponde a la pasarela de entrada, A a autenticación, D a disponibilidad, R a reservas, P a pagos y N a notificaciones.

| Campo | Convención |
| --- | --- |
| id, inicio | Identificador ficticio y fecha local en formato mes-día hora:minuto. |
| tipo, severidad | Categoría narrativa y nivel de impacto del caso. Datos de revisión. |
| candidatos, alertas | Inventario supuesto al corte y subconjunto con síntomas. Se fija directamente el resultado de observar la ruta y sus vecinos. |
| despliegues | Servicio y minutos antes del inicio, separados por `|` cuando hay varios eventos. El guion conserva hasta 120 minutos para probar eventos fuera de la hora de interés. El signo `-` indica historial conocido sin cambios y `?` historial desconocido. |
| det, inv, rec | Minutos desde el inicio hasta detección, apertura de investigación y restauración, respectivamente. |
| dur | Minutos desde la apertura hasta la identificación supuesta. Puede faltar. E06 y E14 ilustran identificación posterior a la restauración. |
| inicial | Primer servicio investigado como origen, vacío si no se propone uno. |
| principales, contribuyen | Papeles estipulados en el caso. `-` indica ningún agravante y `?` una referencia sin resolver. En los casos resueltos se estipula que los restantes candidatos se descartaron. Esta convención solo vale para los guiones. |
| mecanismo | Explicación del caso y de los papeles supuestos. E13 tiene dos principales. E09 y E18 son ambiguos. |

## Tablas de salida

[observacion.csv](observacion.csv) contiene 84 filas, una por clave `(incident_id, service_id)`. Representa la información disponible al detectar el episodio. Los identificadores sirven para agrupar y unir, sin entrar como predictores.

| Campos | Definición |
| --- | --- |
| incident_start, detection_time | Inicio observable y detección del incidente. |
| candidate_services, affected_services, alert | Lista de candidatos, lista con síntomas y marca de alerta del candidato de la fila (1 o 0). |
| latency_p95_ms, error_rate, request_count | Percentil 95 en ms, fracción de solicitudes con error entre 0 y 1 y volumen de solicitudes en los cinco minutos terminados en la detección. |
| deployment_history_available | 1 si la ventana tiene cobertura, 0 si se desconoce. |

[despliegues.csv](despliegues.csv) contiene activaciones de versiones. La clave `incident_id` vincula el historial del caso con el servicio `deployment_service`, el momento efectivo `deployment_timestamp` y el código ficticio `deployment_version`. Las versiones se numeran por servicio en orden temporal. Un registro a 60 minutos entra en la ventana y uno a 78 queda fuera. E10 conserva dos activaciones de R. Para una unión por candidato hay que agregar antes los eventos por episodio y servicio. Si falta cobertura, la ausencia de filas no equivale a cero cambios.

[revision.csv](revision.csv) usa la misma clave de dos columnas que la observación y se mantiene aparte. Contiene solo contexto retrospectivo o información determinada después del corte.

| Campos | Definición |
| --- | --- |
| incident_type, severity | Tipo y severidad del escenario. |
| diagnosis_start, diagnosis_end | Apertura de la investigación y momento de la identificación del origen supuesto. E21 carece de hora de identificación pese a tener referencia ilustrativa. |
| resolution_time, incident_end | Instante de restauración. En estos ejemplos coincide con el fin del incidente. No es una duración. |
| initial_diagnosis | Primer servicio señalado, sin completar los datos ausentes. |
| validated_root_cause, evidence_type | El primer campo queda siempre vacío por falta de evidencia operacional. El segundo identifica todos los casos como ilustrativos. |
| scenario_roots, diagnosis_correct | Conjunto hipotético de principales y acierto inicial del episodio (1 si pertenece, 0 si discrepa, vacío si falta información). |
| causal_relevance | Grado supuesto del servicio en el guion, 2 principal, 1 agravante y 0 descartado. Queda vacío en los casos sin resolver. Nunca se usa como predictor. |

## Construcción y comprobación de los indicadores

El programa genera mediciones ilustrativas reproducibles mediante un generador local inicializado con los códigos de incidente y servicio. Varía volumen, latencia y errores según la presencia y el tipo de síntoma. E01 fija las mediciones que aparecen en la matriz del perfil. Los volúmenes son de todo el servicio y no corresponden a una sola solicitud. Los valores no se calibraron contra distribuciones de la empresa.

Se cuenta una vez cada episodio, nunca una vez por candidato. El tiempo de diagnóstico se mide solo con ambas marcas. El error exige hipótesis inicial y al menos un principal del guion. La proximidad exige cobertura y alguna activación de un candidato en el intervalo cerrado a izquierda y abierto a derecha de 60 minutos antes del inicio. Los casos con cobertura sin cambios cuentan en el denominador. [resumen.tex](resumen.tex) contiene la tabla generada que lee el documento.

Para E01, las ganancias de G, R, P y D son 0, 1, 3 y 0. El orden GRDP excluye a P de los tres primeros y obtiene 0,1738. PGRD incluye al principal primero y al contribuyente tercero y obtiene 0,9639. Estos órdenes no proceden de las cuatro configuraciones de investigación.
