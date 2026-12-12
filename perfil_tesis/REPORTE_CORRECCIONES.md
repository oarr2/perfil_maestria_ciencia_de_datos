# Reporte interno de correcciones del perfil de tesis

**Versión para revisión académica.** Este informe no se incorpora al PDF. Se revisaron la conversación con el docente, la evaluación de plataforma, el perfil anterior, su bibliografía y las dos plantillas UMSA de perfil (PDF y LaTeX). La actualización de la rama local hasta `162088a` incorporó los dos textos de observaciones publicados en `main`. Las modificaciones del perfil están limitadas a `perfil_tesis/`.

## 1. Correspondencia con las observaciones

| Observación | Interpretación de la conversación | Cambios implementados |
| --- | --- | --- |
| Ambigüedad entre clasificación y ranking | Entre 3:33 y 9:56 el docente pide precisar comparación, respuesta e indicador. Contempla la opción multiclase y desaconseja la dicotomía. | Portada, secciones 1 a 11, objetivos y matriz de trazabilidad. El resultado principal es el cambio medio de NDCG@3 de LM_DEPLOY respecto de LM_BASE. La pregunta está en 3.4, página interna 11. |
| Falta de diagnóstico | Entre 10:07 y 12:26 pide dimensionar el problema antes de modelarlo y distinguir funciones, indicadores y orden. | Sección 3.1, tabla 1, ecuaciones 1 a 9, ejemplo E01 y anexo A. Se separan historial, población evaluable y denominadores válidos por indicador. Se incluyen archivos reproducibles y diccionario en `diagnostico/`. |
| Incidentes multicausales | Entre 12:31 y 15:59 recomienda delimitar la investigación al problema que se pretende resolver. | Secciones 3.3, 8, 11.4, 11.5 y 11.9. Se admiten contribuciones documentadas y varios principales con respaldo individual. Las hipótesis rivales sin resolver permanecen indeterminadas. No se intenta reconstruir todas las combinaciones de fallas. |

Se conservan la estructura institucional, el enfoque cuantitativo retrospectivo, las cuatro configuraciones y el cronograma relativo de diez meses. La portada y la sección 7 comparten el mismo título. Se corrigieron las tildes del nombre según la transcripción. El tutor figura por confirmar.

## 2. Decisiones matemáticas

- **Respuesta.** Se adoptó una sola variable ordinal de tres clases por par. El valor 2 identifica un origen principal documentado, 1 una contribución agravante respaldada y 0 una participación descartada tras revisión. La ausencia de evidencia se conserva sin grado. Un vector por incidente reúne varios candidatos. No constituye un modelo multisalida.
- **Alternativa considerada.** Para una respuesta multivariante numérica se necesitarían dos mediciones defendibles por servicio. Los materiales disponibles no cuantifican el daño atribuible a cada contribuyente. Recodificar el mismo dictamen o usar la intensidad de un síntoma introduciría información redundante o una interpretación injustificada. Por eso el título habla de relevancia graduada. Conviene confirmar con el docente la aceptación de esta variante multiclase antes del trabajo de campo.
- **Representación.** En las ecuaciones 10 a 14 se separan grados, bloques de matriz, puntuaciones y permutaciones. Las ecuaciones 17 y 18 definen el contexto de despliegue por candidato y la codificación de ausencia estructural. Un historial incompleto no equivale a cero activaciones.
- **Modelos.** LambdaMART aprende preferencias por incidente y produce una puntuación real. Random Forest clasifica filas en tres categorías y ordena por ganancia esperada, igual a la probabilidad estimada de grado 1 más tres veces la de grado 2. Ambos usan la escala de ganancias 0, 1 y 3. Se conservan LM_BASE, LM_DEPLOY, RF_BASE y RF_DEPLOY.
- **Evaluación.** Se normaliza con el orden ideal de los grados de cada incidente, incluso con varios servicios de grado 2. El corte se acota por la longitud de la lista. MRR, Top-1 y Top-3 atienden al primer principal y se interpretan como complementos. El perfil explica el efecto de las listas cortas.
- **Inferencia.** La hipótesis se refiere a la media de las diferencias por incidente. Se propone un intervalo percentil bilateral y un límite unilateral para la decisión, con 10 000 remuestreos de familias completas cuando la independencia entre familias y el volumen lo permitan. Wilcoxon no contrasta directamente esa media. Friedman, McNemar y Q de Cochran no son necesarios para el contraste elegido. Al no ejecutar pruebas secundarias confirmatorias, tampoco se aplica Holm.

## 3. Evidencia, viabilidad y límites

No se localizaron tickets, trazas, series de monitoreo ni historiales de activaciones verificables de la empresa. Los archivos de registro de compilación de LaTeX no contienen ese material. Se crearon 21 escenarios ficticios, 84 pares y 16 registros de activación. Ningún campo de causa validada se completó con datos inventados. Los papeles hipotéticos están separados de ese campo y la procedencia está marcada en cada fila de revisión.

Los casos permiten verificar 18 duraciones de diagnóstico, 17 comparaciones iniciales y 19 historiales de despliegue con cobertura. Los recuentos de enero, febrero y marzo del ejemplo son 6, 8 y 7. Las cifras son ilustrativas. El diagnóstico de la empresa queda pendiente del acceso autorizado. No se entrenaron modelos ni se atribuyó una mejora empírica a los despliegues.

Se proponen cinco minutos de observación hasta la detección y una hora de activaciones estrictamente anteriores al inicio. Se fijó esta última en vez de optimizarla en la prueba. Se reemplazó la partición aleatoria agrupada por tres tramos cronológicos de 60 %, 20 % y 20 % de la duración autorizada, con exclusión documentada de familias que cruzan límites. El ajuste se realiza en desarrollo y la comparación final en una prueba reservada. Son decisiones de diseño, sujetas a comprobar cobertura y viabilidad antes de evaluar.

Quedan pendientes la autorización y las fechas reales, la designación de revisores, la capacidad de distinguir documentalmente los tres grados, la cantidad de familias independientes y el umbral de mejora de interés operativo. El filtro de adjudicación completa puede excluir incidentes de difícil diagnóstico. Se pide cuantificar la cobertura, los motivos de exclusión y los sesgos de selección. Los casos ambiguos podrán aportar a los indicadores que sí admitan sus datos.

## 4. Bibliografía y control de calidad

Se conservaron las 17 entradas originales y se incorporaron Cohen (1968) para la concordancia ponderada y Davison y Hinkley (1997) para el remuestreo. Se añadieron identificadores visibles, se protegieron las mayúsculas de nombres técnicos y se trataron como sin fecha las páginas de documentación continua sin año de publicación sustentado. Se mantuvieron natbib y apalike.

La revisión local comprobó la correspondencia entre las 19 claves citadas y las 19 entradas, así como su inclusión en el PDF. Las consultas públicas de metadatos a Crossref y a las páginas de las fuentes recibieron HTTP 403 de la red del entorno. Queda pendiente el cotejo editorial externo de autores, fechas, identificadores y enlaces. En particular, la entrada heredada de Barata conserva la autoría abreviada y debe cotejarse con la ficha editorial.

| Verificación | Resultado |
| --- | --- |
| `python3 diagnostico/ejemplos.py --check` | Coinciden los CSV y la tabla generada. Se comprobaron faltantes, claves, cronología y el cálculo de E01 con NDCG@3 de 0,1738 y 0,9639 para dos órdenes hipotéticos. |
| Compilación limpia con el comando de README | PDF de 37 páginas físicas, con portada, dos páginas de índice y 34 páginas de numeración arábiga. La segunda ejecución de latexmk confirmó que el archivo estaba actualizado. |
| LaTeX y BibTeX | Sin errores, referencias indefinidas, avisos finales de compilación ni cajas desbordadas. BibTeX registró cero advertencias. |
| Estructura y lectura | 29 ecuaciones numeradas, 9 tablas, 6 objetivos específicos y 36 marcadores del PDF. Se revisaron las páginas renderizadas, los márgenes, la numeración, el índice, las referencias y la correspondencia de las cifras con la tabla. |
| Archivos | Se compiló en un directorio temporal y se trasladó el PDF verificado al proyecto. Los auxiliares de compilación antiguos de Git se dejaron intactos. Las plantillas y materiales de clase no se editaron. |
