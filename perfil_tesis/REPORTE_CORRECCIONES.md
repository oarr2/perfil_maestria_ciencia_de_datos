# Reporte interno de correcciones del perfil de tesis

**Versión para revisión académica en `perfil-respuesta-multivariante`.** Se trabajó sobre la versión de 42 páginas del commit `7366b42`. Este reporte queda fuera del documento académico. Las páginas indicadas a continuación corresponden a la numeración arábiga del nuevo PDF.

## 1. Observaciones y cambios verificables

Se contrastaron `conversacion_sobre_observaciones.txt`, `observaciones_plataforma.txt`, el perfil existente y las plantillas UMSA del repositorio. Se dio prioridad a la explicación oral para interpretar las observaciones. La elección metodológica queda sujeta a revisión académica.

| Origen | Observación | Respuesta y ubicación |
| --- | --- | --- |
| Plataforma 1 y docente, 4:29–5:29 | Distinguir precisión de clasificación y calidad del ranking. Nombrar el indicador y los métodos comparados. | Se conserva el título que señala la respuesta multivariante. La única pregunta (3.4, p. 14) nombra NDCG@3 combinado, las dos configuraciones de LambdaMART y el papel complementario del bosque. Se alinean objetivos, justificación, aportes e hipótesis (4 a 9). |
| Docente, 6:24–9:32 | Formular una respuesta multivariante y comparar métodos sobre las mismas respuestas. | Se definen dos variables por servicio, la matriz de dos columnas, su escalarización y los dos mecanismos de aprendizaje (3.3 y 11.7). Se conservan cuatro configuraciones en la tabla 7. La condición multivariante se atribuye a la respuesta. La salida conjunta es propia del bosque. |
| Plataforma 2 y docente, 9:56–11:19 | Dimensionar el problema con datos del sistema y relacionarlos con la respuesta. | La sección 3.1 (pp. 4–10) reúne los indicadores operacionales, dos gráficos y dos tablas. Se cuantifica la diferencia entre principales y servicios marcados y se explicita qué falta para evaluar una intervención efectiva. E01 permanece como ejemplo hipotético de cálculo. |
| Docente, 11:19–12:26 | Aclarar notación, vectores, matrices e indicadores. | Las ecuaciones 1–11 definen el diagnóstico. Las ecuaciones 12–20 distinguen respuesta, predictores, relevancia, puntuación y lista. La tabla 4 sistematiza la notación. Las ecuaciones 21–37 desarrollan el contraste, los modelos y la evaluación. |
| Plataforma 3 y docente, 12:31–15:50 | Admitir varios orígenes documentados y delimitar el alcance. | Se distinguen origen, agravamiento, síntomas propagados e indeterminación (3.3, 8 y 11.4). Cada principal requiere respaldo propio. Se conservan ocho revisiones cerradas multicausales. Se excluyen del alcance la reconstrucción causal exhaustiva, el análisis de código y la remediación automática. |
| Revisión de consistencia | Relacionar variables, escalas, fuentes y objetivos. | Se consolidó la matriz institucional en una tabla horizontal legible (tabla 3, p. 19) con concepto, dimensión, operación, indicador o escala y técnica o fuente. La tabla 10 (p. 35) vincula objetivos, evidencia y procedimientos. Los anexos distinguen mediciones obtenidas y comprobaciones pendientes. |

## 2. Procedencia e integridad

De acuerdo con la información de procedencia disponible, los cuatro CSV de `datos_anonimizados/` proceden de registros operacionales anonimizados del sistema de reservas. Se observan identificadores codificados de episodios, servicios y versiones. No se acreditaron los procedimientos exactos de extracción y anonimización, la continuidad del registro, el alcance de las autorizaciones ni las reglas de conservación. Se analizaron localmente las fuentes, sin modificarlas. Los productos nuevos contienen agregados. Los guiones ficticios de `perfil_tesis/diagnostico/` se mantuvieron separados.

| Fuente | Filas | Episodios | Llave comprobada |
| --- | ---: | ---: | --- |
| `escenarios.csv` | 2.400 | 2.400 | Identificador de episodio |
| `observacion.csv` | 11.359 | 2.400 | Episodio y servicio |
| `revision.csv` | 11.359 | 2.400 | Episodio y servicio |
| `despliegues.csv` | 1.311 | 900 | Episodio, servicio, instante y versión |

- Se encontraron cero duplicados de fila, claves repetidas o incompletas y pares huérfanos. Observación y revisión coinciden uno a uno. Cada asociación de despliegue remite a un candidato. Las listas de alertas y candidatos y los grados informados concuerdan con el resumen. Esta coherencia no verifica la procedencia externa.
- Los inicios abarcan del 1 de abril a las 09:15 al 31 de diciembre de 2025 a las 21:11, hora de Bolivia (UTC−4). Se verificaron zona, orden de marcas y diferencias con las duraciones registradas. Hubo 1.920 episodios normales, 288 advertencias sin incidente y 192 incidentes con 867 pares. Cada incidente pesa una vez en los indicadores generales.
- En los 192 incidentes hay 173 revisiones cerradas, 11 incompletas y 8 con causa indeterminada. Faltan 27 primeras hipótesis, 19 orígenes validados, 35 campos de acierto y 19 horas de identificación. Todos tienen hora de recuperación. En los 867 pares faltan 33 grados causales y 29 marcas de intervención. Los vacíos no se recodificaron.
- Las 1.311 asociaciones representan 784 activaciones distintas por servicio, versión e instante. La antigüedad observada va de 1 a 120 minutos. Seis asociaciones de todo el extracto caen exactamente en el límite de 60 minutos. Hay 98 historiales desconocidos en el total, 21 entre los incidentes y 18 en las revisiones cerradas.
- Se comprobaron rango y presencia de latencia p95, fracción de errores y volumen de solicitudes. No se encontraron segmentos individuales, identificadores de traza, relaciones de llamadas ni relojes completos de disponibilidad que permitan reproducir el grafo previsto. Las narraciones tampoco acreditan por sí solas una secuencia de acción y efecto por candidato.

El [resumen reproducible](diagnostico/operacional/indicadores.json) conserva huellas SHA-256, vacíos por campo y resultados por tramo. Los vacíos de toda una tabla incluyen campos inaplicables a la operación normal.

## 3. Indicadores recalculados

La asignación mensual utiliza el inicio local. De abril a diciembre se observaron **22, 20, 18, 25, 21, 20, 28, 18 y 20** incidentes. La media fue 192/9 = 21,33 incidentes por mes representado. La serie describe el extracto. No se puede inferir una incidencia por unidad de tráfico ni convertir un período sin datos en cero incidentes.

La severidad fue baja en 39 casos (20,31 %), media en 92 (47,92 %), alta en 46 (23,96 %) y crítica en 15 (7,81 %). Los 61 de severidad alta o crítica representan el 31,77 % de los 192. La combinación de severidad y múltiples candidatos justifica examinar el orden de inspección temprana.

| Indicador | Numerador y base | Resultado |
| --- | --- | --- |
| Diagnóstico | 7.996 minutos desde apertura hasta identificación en 173 revisiones cerradas con referencia | Media 46,22 min, mediana 46,00, cuartiles 26 y 66 |
| Recuperación | 16.091 minutos desde inicio hasta restablecimiento en 192 incidentes | Media 83,81 min, mediana 86,50, cuartiles 61,50 y 103,25 |
| Error inicial | 45 hipótesis fuera de los principales entre 147 comparables | 30,61 % |
| Servicios con alerta | 408 servicios contados dentro de 192 incidentes | Media 2,13 y 155/192 con varias alertas (80,73 %) |
| Candidatos | 867 pares en 192 incidentes | Media 4,52 y 144/192 con más de tres candidatos (75,00 %) |
| Despliegue previo | 57 incidentes con activación de un candidato sobre 171 con historial disponible | 33,33 %, con 114 casos cubiertos sin activación en la hora previa |
| Discordancia registrada | 43 conjuntos de servicios marcados diferentes de los principales entre 173 revisiones cerradas | 24,86 % |

**Cotejo preliminar.** Coinciden los recuentos, indicadores y distribuciones de referencia a la precisión solicitada. El valor exacto 408/192 = 2,125 se presenta como 2,13. La corrección sustantiva afecta al significado del 24,86 %. Esa proporción describe marcas registradas. La correspondiente a eficacia verificada sigue sin estimarse.

La identificación fue posterior al restablecimiento en 25 casos. Ambos intervalos pueden superponerse y no se suman. En el extracto, `resolution_time` coincide con `incident_end`. Se utilizó la primera como marca operativa. Falta corroboración independiente del restablecimiento.

El error exige hipótesis inicial y revisión cerrada con `validated_root_cause` coherente con las filas de grado 2. Ante varias causas basta pertenecer al conjunto. Faltó la hipótesis en 26 de las 173 cerradas. Diez revisiones incompletas tenían `diagnosis_correct` sin causa validada. Quedaron excluidas por falta de referencia aunque existiera `scenario_roots`. Los aciertos informados coinciden con la comprobación de pertenencia en los 147 casos admitidos. La discrepancia muestra la dificultad de identificar al primer candidato.

La ventana de despliegues es `[inicio − 60 minutos, inicio)`. Se agregaron las asociaciones antes de contar incidentes y se mantuvieron fuera los historiales desconocidos. La proximidad temporal no demuestra que el cambio provocara la falla.

## 4. Respuesta bivariada y viabilidad

Se registró `recovery_intervention` como `Z`. Su sentido documental sigue sin confirmación adicional. El valor 1 indica marca positiva y 0 marca negativa. Se necesitará comprobar tanto el aporte efectivo a la recuperación como la ausencia documentada de ese aporte para asignar `Y2`. Un dato ausente o ambiguo quedará sin calificar.

| Grado causal | Z = 0 | Z = 1 | Pares | Incidentes que aportan Z = 0 / Z = 1 |
| --- | ---: | ---: | ---: | ---: |
| Descartado | 547 | 22 | 569 | 173 / 22 |
| Contribuyente | 18 | 21 | 39 | 18 / 21 |
| Principal | 1 | 180 | 181 | 1 / 172 |
| Total de pares | 566 | 223 | 789 | 173 incidentes distintos |

El 28,26 % de los pares tiene marca positiva. Los pares están agrupados por incidente y un incidente puede aportar varias categorías. La V de Cramér es 0,895, de carácter descriptivo. En 42 de los 43 incidentes discordantes se marcaron los principales y otros servicios. En el restante un principal carece de marca positiva. Hay variación dentro de cada papel causal y una combinación muy escasa. Esto motiva verificar la segunda dimensión, sin presumir independencia o valor predictivo adicional.

**Selección acumulativa.** De los 2.400 episodios, 192 son incidentes, 173 tienen ambas horas de diagnóstico, 173 conservan referencia principal cerrada y los mismos 173 tienen ambos campos completos por servicio. Sin exigir cierre, 184 listas tienen los dos campos completos. Al exigir historial quedan 155. Los 155 contienen a los servicios de referencia, al menos dos candidatos y variación de perfiles. Los 708 pares resultantes son candidatos a revisión. No puede establecerse aún cuántos satisfarán la validación de eficacia, trazas, disponibilidad y cobertura real de candidatos.

Se fijó 60/20/20 sobre los 275 días calendario. Cada tramo incluye el límite inicial y excluye el final, a las 00:00 locales. Los códigos descriptivos 0–5 son `2Y1 + Z` y solo ilustran el soporte potencial de la escalarización.

| Tramo | Período incluido de 2025 | Incidentes | Cerrados | Posibles | Pares posibles | Con cambio | Pares por código 0, 1, 2, 3, 4, 5 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| Entrenamiento | 1 abr. a 12 sep. | 111 | 100 | 92 | 412 | 31 | 286, 11, 10, 11, 0, 94 |
| Validación | 13 sep. a 6 nov. | 46 | 43 | 38 | 173 | 14 | 117, 6, 3, 6, 1, 40 |
| Prueba | 7 nov. a 31 dic. | 35 | 30 | 25 | 123 | 8 | 91, 3, 1, 1, 0, 27 |

Las clases marginales están presentes en cada tramo. El único principal con marca 0 aparece en validación. Se conservaron las fechas y no se fabricaron casos. No hay claves documentadas de familias. Veinticinco incidentes posibles en prueba y una categoría ausente impiden dar por suficiente el respaldo para subgrupos o garantizar potencia.

## 5. Decisiones matemáticas y estadísticas

- El par incidente-servicio tiene un vector de respuesta con papel causal ordinal (0, 1, 2) e intervención efectiva binaria (0, 1). Las filas de la matriz de dos respuestas están alineadas con las de predictores. El incidente es la unidad de ordenamiento, comparación y ponderación.
- LambdaMART recibe una etiqueta escalar `r = 2Y1 + Y2`. Las seis combinaciones son recuperables mediante cociente y resto enteros. La prioridad causal es lexicográfica en el orden ideal. El algoritmo aprende una puntuación por candidato y no se atribuye al modelo una salida bivariada conjunta.
- Se reemplazó la ganancia exponencial combinada por `g(r) = r`. La puntuación del bosque equivale a `2 E[Y1 | X] + P(Y2 = 1 | X) = E[g(r) | X]` por linealidad. Con la ganancia exponencial esa igualdad fallaba. Las arquitecturas comparten utilidad, aunque persiguen objetivos de ajuste distintos. Ordenar por ganancia esperada no garantiza maximizar el NDCG esperado.
- Se separaron el corte de evaluación y el truncamiento del aprendizaje. Ambos se fijaron en tres. La ecuación 27 conserva el descuento de ambas posiciones para los pares considerados por la implementación. Se explicitó la pendiente logística unitaria y la desactivación de la normalización adicional. El [README](README.md) documenta los argumentos de LightGBM.
- En E01, `r = (0, 3, 5, 0)` y el IDCG@3 combinado es 6,8928. Los órdenes GRDP y PGRD obtienen 0,2746 y 0,9430. Para el papel causal, con ganancias (0, 1, 3), dan 0,1738 y 0,9639. Para la intervención, con ganancias (0, 1), dan 0,3869 y 0,9197. El ejemplo de probabilidades del bosque produce 2,8. Son comprobaciones matemáticas.
- Una ganancia ideal nula deja el NDCG de esa dimensión sin estimar. Cada media informará su denominador y las diferencias compartirán incidentes. MRR, Top-1 y Top-3 usan la posición del primer principal. Si mejora el indicador combinado y empeora el causal, se informará el deterioro. La sensibilidad a acciones eficaces distintas de una reversión queda condicionada a identificar el tipo de acción.
- Solo se contrasta la diferencia media pareada de NDCG@3 combinado entre `LM_DEPLOY` y `LM_BASE`, con alternativa positiva fundada antes de conocer predicciones. `RF_BASE` y `RF_DEPLOY` aportan comparaciones complementarias. El remuestreo propuesto conserva familias completas, listas pareadas y el peso por incidente. Se aplazará la inferencia si faltan familias identificables, suficientemente numerosas y aproximadamente independientes.
- No se sustituirá la segunda respuesta por una duración. Si no se logra acreditarla se ampliarán las fuentes y se revisará la viabilidad antes del ajuste. Una redefinición requiere reformular la metodología. Las acciones, los tiempos posteriores, el dictamen y las etiquetas quedan excluidos de los predictores.

## 6. Bibliografía y comprobaciones

Se conservaron el estilo `apalike-es.bst` y las fuentes existentes. Se incorporaron Miettinen para escalarización, Ke y colaboradores para LightGBM, la distribución oficial de LightGBM 4.7.0 y el manual de scikit-learn 1.8 para árboles de salida múltiple. Burges fundamenta LambdaRank y LambdaMART, Breiman el bosque, Järvelin y Kekäläinen la ganancia graduada y Davison y Hinkley el remuestreo. Los parámetros y las limitaciones de este estudio son decisiones de diseño.

Se cotejaron la implementación y los parámetros de la distribución de LightGBM 4.7.0 y el comportamiento de la interfaz de scikit-learn 1.8.0. La revisión anterior había documentado comprobaciones de Barata y colaboradores, DORA y Treynor Sloss. En esta revisión las consultas a Crossref y sitios editoriales devolvieron bloqueos HTTP 403. **Queda pendiente el cotejo externo integral de los metadatos y del respaldo textual de cada publicación.** La comprobación de las claves y la compilación de la bibliografía solo acreditan consistencia interna.

| Control ejecutado | Resultado |
| --- | --- |
| `analizar.py --check` | Se reprodujeron exactamente JSON, LaTeX y dos figuras en el entorno de trabajo y en un entorno virtual limpio. Se fijó `fonttools` para evitar diferencias binarias de fuentes incrustadas. |
| Recálculo independiente con la biblioteca estándar | Se reconstruyeron tiempos, frecuencia, error, alertas, candidatos, proximidad, discordancia, celdas y conteos preliminares desde observación, revisión y despliegues. Coinciden con los agregados. |
| `pruebas.py -v` | Siete pruebas superadas. Incluyen el orden ideal e inverso, listas cortas, empates, varios principales, ausencia de intervenciones, las seis combinaciones, ideal nulo, E01, bosque y límites de la hora previa. |
| `ejemplos.py --check` | Reproduce los archivos ficticios históricos por separado y comprueba los ejemplos matemáticos actualizados. |
| `comprobar_modelos.py` | Se comprobó NDCG@3 nativo con ganancias explícitas, parámetros de entrenamiento y probabilidades de dos salidas sobre matrices ficticias. No se ajustaron modelos operacionales ni se ejecutó el contraste. |
| Compilación limpia con latexmk, pdfLaTeX, BibTeX y natbib | 44 páginas físicas, con portada, dos páginas de índice y 41 páginas numeradas. Sin errores ni advertencias en los registros finales, citas pendientes, referencias indefinidas o cajas desbordadas. |
| Revisión del PDF | Se revisaron las páginas renderizadas, la matriz apaisada, figuras, fórmulas, tablas, cortes de palabras, índice y bibliografía. Se comprobó la secuencia de páginas, los destinos internos y la numeración de 37 ecuaciones, 13 tablas y 2 figuras. Las 25 entradas de la base aparecen en la bibliografía. |

## 7. Pendientes y archivos de la entrega

Se deben confirmar autorización y custodia, respaldos por servicio, revisores, acciones y efectos, trazas, ventanas y disponibilidad al corte, cobertura de candidatos, identificación de recurrencias y suficiencia para la inferencia. Falta acordar el umbral de interés operativo. La gestión de portada se conservó y el tutor sigue por confirmar. El cronograma es relativo. No se presume aprobación del docente.

Cambios dentro de `perfil_tesis/`.

- `main.tex`, `main.pdf` y `biblio.bib` contienen el perfil revisado.
- `README.md`, `REPORTE_CORRECCIONES.md` y `diagnostico/README.md` documentan la ejecución y la revisión.
- `diagnostico/analizar.py`, `diagnostico/requirements.txt`, `diagnostico/pruebas.py`, `diagnostico/comprobar_modelos.py` y `diagnostico/ejemplos.py` permiten reproducir el análisis y las comprobaciones.
- `diagnostico/operacional/` contiene `indicadores.json`, `resumen.tex`, `frecuencia.pdf` y `tiempos.pdf`.

Los datos originales, las plantillas, los materiales de clase, el estilo bibliográfico, los CSV ficticios y la tabla histórica permanecen intactos. No se realizó una fusión con `main`.

## 8. Revisión editorial final

Se revisó la versión de 44 páginas del commit `ac565b1`. Se eliminaron las dos alusiones al autor en tercera persona y se mantuvo el nombre de portada, Oscar Antonio Rondo Rodríguez. Se corrigieron la concordancia, la puntuación y la división silábica, se acortaron oraciones y se distinguió el diagnóstico realizado de las actividades previstas.

La sección 3.1 explica el alcance de la marca registrada `Z`. Los criterios para adjudicar la intervención efectiva `Y₂` se concentran en 11.4. Se consolidaron las condiciones de autorización y uso de datos en 11.3, la elegibilidad en 11.5, la disponibilidad de trazas en 11.6 y las restricciones de la comparación temporal y la inferencia en 11.8 y 11.10. El anexo B resume los datos disponibles y los controles previstos por fuente.

Se cotejaron las fuentes con el commit de partida. Permanecen intactos el título, la pregunta, los objetivos, las hipótesis, las 37 ecuaciones, las cifras, los denominadores, las tablas estadísticas, las dos figuras y el cronograma. Se conservaron los criterios de selección y adjudicación, los modelos, las cuatro configuraciones, las métricas, la partición temporal y el bootstrap por familias. No se recalcularon indicadores ni se modificaron datos o programas de análisis.

La compilación limpia con latexmk, pdfLaTeX y BibTeX produjo 44 páginas sin errores, advertencias, referencias indefinidas ni desbordes. Se revisaron visualmente el índice, las fórmulas, las tablas, las figuras, los anexos y la bibliografía. Las 25 referencias figuran en el PDF. La revisión editorial se limitó a `main.tex`, `main.pdf` y este reporte.
