# Casos ilustrativos de la sección 3.1

**Escenario ilustrativo.** Los 21 episodios son guiones ficticios de operación, escritos para el perfil y ambientados en una empresa boliviana de reservas (pasarela, autenticación, disponibilidad, reservas, pagos con cobro mediante QR interbancario y notificaciones, horario de Bolivia UTC−4). **No provienen de la empresa ni de ningún registro real.** El perfil los presenta en meses relativos (mes 1, mes 2 y mes 3). Las marcas ISO de los CSV, de enero a marzo de 2025, son convencionales y solo sirven para ordenar y calcular intervalos. Las referencias a vacaciones, feriados o Carnaval son contexto narrativo. Los mecanismos y las intervenciones se fijaron al escribir los escenarios. No se revisaron tickets reales ni se dedujeron causas de la latencia. Las frecuencias no estiman prevalencia. No se simulan trazas completas ni se ejecutan modelos.

## Reproducir

Desde `perfil_tesis/`, con Python 3.10 o posterior, sin dependencias externas y con las aserciones activadas, ejecutar

```bash
python3 diagnostico/ejemplos.py --check
```

El comando reconstruye en memoria las tres tablas CSV y las filas LaTeX, comprueba marcas temporales, claves, recuentos, denominadores y valores citados y compara los archivos con los guardados. Prueba además la agregación lexicográfica `r = 2·y1 + y2`, listas cortas, empates en la relevancia, dos principales, ausencia de ganancia ideal, la matriz de respuestas de E01, las dos listas hipotéticas de E01 con la relevancia combinada y con cada componente, y el ejemplo numérico del Random Forest de salida múltiple. Para regenerar los archivos se usa `python3 diagnostico/ejemplos.py` sin opciones. Si se modifica el diseño de los casos hay que revisar los valores de control y la interpretación en el perfil.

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
| intervenidos | Servicios sobre los que el guion documenta una acción de mitigación que contribuyó a restablecer la operación (y2 = 1). Los demás candidatos valen 0. Las letras después de `?` quedan sin determinar, por ejemplo `?RP` en E09, donde se reiniciaron dos servicios a la vez. `?` solo deja todo el caso sin determinar (E18) y `-` indica que no se intervino ningún candidato. En los casos resueltos la intervención se fija para todos los candidatos. |
| mecanismo | Explicación del caso, de los papeles supuestos y de la acción de recuperación. E13 tiene dos principales. E09 y E18 son ambiguos. En E03 se revierte autenticación sin efecto, por lo que vale 0. En E08 se escala la pasarela, sin papel causal pero intervenida. En E11 se actúa sobre el agravante y se aplaza la corrección del origen. |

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
| causal_relevance | Primera respuesta, papel causal y1: 2 principal, 1 agravante y 0 descartado. Queda vacío en los casos sin resolver. Nunca se usa como predictor. |
| recovery_intervention | Segunda respuesta, intervención en la recuperación y2: 1 intervenido, 0 no intervenido y vacío si no se puede determinar. Nunca se usa como predictor. |

## Construcción y comprobación de los indicadores

El programa genera mediciones ilustrativas reproducibles mediante un generador local inicializado con los códigos de incidente y servicio. Varía volumen, latencia y errores según la presencia y el tipo de síntoma. E01 fija las mediciones que aparecen en la matriz del perfil. Los volúmenes son de todo el servicio y no corresponden a una sola solicitud. Los valores no se calibraron contra distribuciones de la empresa.

Se cuenta una vez cada episodio, nunca una vez por candidato. El tiempo de diagnóstico se mide solo con ambas marcas. El error exige hipótesis inicial y al menos un principal del guion. La proximidad exige cobertura y alguna activación de un candidato en el intervalo cerrado a izquierda y abierto a derecha de 60 minutos antes del inicio. Los casos con cobertura sin cambios cuentan en el denominador. La discordancia Ψ (ecuación 9 del perfil) exige origen resuelto e intervención determinada para todos los candidatos. Cuenta los casos en que el conjunto intervenido difiere del de principales: 4 de 19 (E01, E08, E11 y E19), es decir 21,05 %. De los 84 pares, 79 tienen la intervención determinada y 23 de ellos valen 1. [resumen.tex](resumen.tex) contiene la tabla generada que lee el documento.

Para E01, en el orden G, R, P y D, la matriz de respuestas es `[[0,0],[1,1],[2,1],[0,0]]` y la relevancia combinada `r = (0,3,5,0)`. Con ganancias `2^r − 1`, que coinciden con el `label_gain` por defecto de LightGBM (comprobado con LightGBM 4.7.0), valen 0, 7, 31 y 0. El orden GRDP excluye a P de los tres primeros y obtiene un NDCG@3 de 0,1247. PGRD incluye al principal primero y al contribuyente tercero y obtiene 0,9741. Con solo el papel causal (ganancias 0, 1 y 3) se obtienen 0,1738 y 0,9639, y con solo la intervención (ganancias 0 y 1), 0,3869 y 0,9197. Estos órdenes no proceden de las cuatro configuraciones de investigación.
