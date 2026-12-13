# Reporte interno de correcciones del perfil de tesis

**Versión para revisión académica.** Este informe no forma parte del PDF. Esta revisión parte de la rama `perfil-tesis-corregido` y se trabajó en `perfil-respuesta-multivariante`. Se releyeron completas la conversación con el docente (`conversacion_sobre_observaciones.txt`) y la evaluación de la plataforma (`observaciones_plataforma.txt`). Cuando ambas difieren, prevalece lo que indicó el docente. Los cambios se limitan a `perfil_tesis/`.

Las páginas citadas son las de numeración arábiga del PDF compilado (`main.pdf`, 42 páginas físicas: portada, dos de índice y 39 numeradas).

## 1. Correspondencia entre observaciones y cambios

| Observación | Origen | Dónde se atiende (sección y página) |
| --- | --- | --- |
| Ambigüedad entre «precisión de clasificación» y «calidad del ranking» | Plataforma, observación 1. Docente, 3:33–6:39 | Título (portada y sección 7, p. 16). Pregunta 3.4 (p. 14), que nombra el indicador (NDCG@3 medio) y la comparación (LM_DEPLOY frente a LM_BASE). Objetivo general 4.1 (p. 14). Indicador principal en 11.9 (pp. 30–31). |
| Pasar de respuesta univariante a multivariante, con dos variables de respuesta, y que el modelo de comparación también reciba la respuesta multivariante | Indicación oral del docente, 4:35–5:06 y 6:45–9:32 | 3.3 completa (pp. 11–13): ecuaciones 11 a 17, «Elección de la respuesta», matriz $Y_i$ y relevancia combinada. Modelos en 11.7 (pp. 26–28): LambdaMART con $r$, ecuaciones 24 a 26, y Random Forest de salida múltiple, ecuación 27. Tabla 6 (p. 28). Hipótesis 9.1 y 9.2 (pp. 17–18). Tabla 2 (p. 19). |
| No usar una respuesta dicotómica sola; multiclase si fuera clasificación | Docente, 8:11–8:52 | La respuesta es el par $(y^1, y^2)$. $y^1$ conserva sus tres niveles e $y^2$ nunca se usa aislada (3.3, p. 12). El bosque clasifica $y^1$ en tres clases e $y^2$ en dos (11.7, p. 27). |
| Incluir en la pregunta la comparación y el indicador | Docente, 4:29–5:29 y 6:24–6:39 | Pregunta 3.4 (p. 14). |
| Falta de diagnóstico cuantitativo; dimensionar la severidad y describir el problema antes de modelarlo | Plataforma, observación 2. Docente, 9:56–11:19 | 3.1 (pp. 4–10): evidencia externa verificada al inicio (p. 4), ecuaciones 1 a 9, nuevo indicador de discordancia Ψ (ecuación 9, p. 7), tabla 1 (p. 8) y ejemplo E01 (p. 10). Tabla 10 «Cifras agregadas solicitadas a la organización» del anexo A (p. 39). |
| Conectar el diagnóstico con la variable multivariante | Docente, 10:42–11:04 | Subsección «Intervención en la recuperación» de 3.1 (p. 7), fila de Ψ en la tabla 1 (p. 8) e interpretación de los cuatro casos discordantes (p. 9). |
| Más ecuaciones, vectores y matrices; notación clara | Docente, 11:19–12:26 | Vector $\mathbf y_{is}$ (ecuación 13), matrices $X_i$ e $Y_i$ (ecuación 14), $\mathbf r_i=Y_i(2,1)^\top$ (ecuación 16), $Y_{\mathrm{E01}}$ (ecuación 17). Las posiciones pasan a $\ell$ y el primer puesto principal a $\rho_i^q$, para no confundirlos con la relevancia $r_{is}$ (pp. 13 y 30–32). |
| Incidentes multicausales | Plataforma, observación 3. Docente, 12:31–15:59 | Se mantiene la delimitación de la versión anterior: varios principales con respaldo propio y contribuyentes (3.3, 8 y 11.4). La segunda respuesta registra además las acciones de recuperación sobre varios servicios. Una acción simultánea sin distinción queda indeterminada (tabla 4, p. 23). |
| Forma: «and», «3 edition», «pages» en la bibliografía | Revisión interna | Estilo local `apalike-es.bst` (bibliografía, pp. 36–37). |
| Forma: corte «de-spliegue» en el objetivo 4 | Revisión interna | `\babelhyphenation` en el preámbulo. Explicación en `README.md`. |
| Forma: «et al.» en Barata (2026) | Revisión interna | Los cinco autores se verificaron con Crossref (p. 36). |

## 2. Decisiones matemáticas

- **Respuesta multivariante (nueva decisión).** Cada par incidente-servicio tiene dos respuestas. La primera, $y^1_{is}\in\{0,1,2\}$, es el papel causal (descartado, contribuyente o principal), igual que el grado de la versión anterior. La segunda, $y^2_{is}\in\{0,1\}$, es la intervención en la recuperación: vale 1 si el acta de restauración o la bitácora documenta una acción de mitigación sobre el servicio (reversión, reinicio, escalado, limitación de reintentos o conmutación) que contribuyó a restablecerlo, y 0 si se revisó el registro y no la hubo. Queda indeterminada sin evidencia. Mide dónde se actuó, no dónde se originó la falla, así que no es una recodificación de $y^1$. El diagnóstico lo muestra con el indicador Ψ: en el escenario ilustrativo, el conjunto intervenido difiere del de principales en 4 de 19 casos.
- **Decisión que reemplaza a la «alternativa considerada».** La versión anterior descartaba dos respuestas por falta de una magnitud de daño atribuible por servicio. Esa objeción desaparece porque la segunda respuesta no es una magnitud de daño, sino un hecho operativo distinto que se documenta en el acta de restauración. Se elimina el párrafo que argumentaba contra dos respuestas y se sustituye por una justificación positiva (3.3, «Elección de la respuesta»). La contingencia queda en una frase (11.5): si las actas no registran la intervención por servicio, la segunda respuesta será el tiempo, en minutos, desde la apertura de la investigación hasta que la bitácora confirma o descarta el servicio.
- **Agregación para LambdaMART.** Se fija de antemano $r_{is}=\varphi(\mathbf y_{is})=2y^1_{is}+y^2_{is}\in\{0,\dots,5\}$. Es un orden lexicográfico: el papel causal domina y la intervención solo desempata dentro de un mismo grado. Las ganancias son $g(r)=2^r-1$ (0, 1, 3, 7, 15 y 31). Con LightGBM 4.7.0 se comprobó que el `label_gain` por defecto produce el mismo NDCG@3 que estas ganancias explícitas. La señal $\lambda$ (ecuación 26) usa el $\Delta$NDCG@3 calculado sobre $r$. El perfil aclara que la respuesta medida es bivariada y que $\varphi$ solo es la forma en que LambdaMART la recibe.
- **Random Forest de salida múltiple.** Clasifica a la vez $y^1$ (tres clases) e $y^2$ (dos clases). Con scikit-learn 1.10 se comprobó que `predict_proba` devuelve una matriz por salida. Ordena por $z=2\,\widehat{\mathbb E}[y^1]+\widehat P(y^2=1)=\widehat{\mathbb E}[\varphi(\mathbf y)]$, igualdad que se cumple por linealidad. El ejemplo da $z=2{,}8$.
- **Evaluación.** El indicador principal es el NDCG@3 sobre $r$. La única hipótesis confirmatoria es $\Delta$ de LM_DEPLOY frente a LM_BASE. Son descriptivos el NDCG@3 calculado solo con $y^1$ (ganancias 0, 1 y 3) y solo con $y^2$ (calculable si hay al menos un intervenido), además de MRR, Top-1 y Top-3 respecto del primer principal. No se aplica Holm. Al exigir al menos un principal, $r_{i[1]}\ge4$ y el denominador ideal es positivo.
- **Adjudicación.** La tabla 4 incluye criterios y ejemplos para $y^2=1$, $y^2=0$ e indeterminado. Una acción aplicada a varios servicios a la vez sin poder distinguir cuál restableció el servicio queda indeterminada. El acuerdo se mide con kappa ponderado para $y^1$ y kappa de Cohen simple para $y^2$, que con dos categorías coincide con la versión ponderada de Cohen (1968). Se declara un riesgo de sesgo a favor del modelo ampliado, porque la reversión de una versión es una intervención frecuente. Por eso se registrará el tipo de acción y se describirán por separado los casos cuya intervención no fue una reversión.
- **E01, verificado con `diagnostico/ejemplos.py`.** $Y_{\mathrm{E01}}=[[0,0],[1,1],[2,1],[0,0]]$ y $\mathbf r=(0,3,5,0)^\top$. NDCG@3 sobre $r$: 0,1247 para GRDP y 0,9741 para PGRD. Solo con $y^1$: 0,1738 y 0,9639. Solo con $y^2$: 0,3869 y 0,9197.

## 3. Diagnóstico, evidencia e integridad

- **Escenario ilustrativo.** Los 21 casos siguen declarados como hipotéticos en el texto, en el título de la tabla 1 y en `diagnostico/README.md`. Se ambientaron en una empresa boliviana de reservas (pagos con QR interbancario, horario UTC−4, vacaciones, un feriado nacional y Carnaval como contexto narrativo). En el texto se usan meses relativos. Las marcas ISO de los CSV se conservan como convencionales. No se afirma en ningún lugar que provengan de la empresa.
- **Fuentes externas verificadas en su original:**
  - Treynor Sloss, B. (2016), «Introduction», capítulo 1 de *Site Reliability Engineering*, editado por Beyer, Jones, Petoff y Murphy (O'Reilly, ISBN 978-1-491-92912-4), sección «Change Management». Texto leído en https://sre.google/sre-book/introduction/: «SRE has found that roughly 70% of outages are due to changes in a live system». Los editores y el ISBN se verificaron en el prefacio del libro.
  - DORA (2026), *DORA's software delivery performance metrics* (https://dora.dev/guides/dora-metrics/, actualizada el 5 de enero de 2026). Definición de *change fail rate*: «The ratio of deployments that require immediate intervention following a deployment». No se citan porcentajes por grupo de desempeño, porque no se verificaron en una fuente primaria.
- **Instrumento para cifras reales.** La tabla 10 del anexo A relaciona cada indicador de las ecuaciones 1 a 9 con el dato agregado que se pedirá. Incluye el porcentaje de incidentes con intervención documentada por servicio.

## 4. Bibliografía y forma

- Se creó `apalike-es.bst`, copia de `apalike.bst` con las cadenas fijas en español: «y», «ed.», «pp.», «p.», «cap.», «En», «(eds.)», «vol.», «núm.» e «Informe técnico». Las citas se compilan como «Järvelin y Kekäläinen (2002)» y Agresti como «3.ª ed.». BibTeX no emite advertencias.
- Barata et al. (2026): según Crossref, los autores son Luís M. Barata, Sérgio Sequeira, Eurico Lopes, Pedro R. M. Inácio y Mário M. Freire, en *Cluster Computing*, 29(5), artículo 309. Se corrigió la entrada.
- La división silábica falla en TinyTeX sin el paquete `hyphen-spanish`, porque `babel[provide=*]` usa otros patrones. Se añadieron excepciones con `\babelhyphenation`. Con los patrones españoles, «despliegue» se divide como «des-plie-gue».
- El resto de las entradas heredadas no se volvió a cotejar en esta revisión.

## 5. Verificación

| Verificación | Resultado |
| --- | --- |
| `python3 diagnostico/ejemplos.py --check` | Coinciden los CSV y la tabla generada. Se comprueban, entre otros, Ψ = 4/19, 79 pares con intervención determinada (23 intervenidos), la matriz y los NDCG@3 de E01 y el ejemplo del bosque. |
| Compilación con el comando del README (latexmk, copia limpia) | Sin errores, referencias indefinidas, `??` ni cajas desbordadas. Solo un aviso informativo: la tabla 2 ocupa una página de flotantes. |
| Revisión visual | Portada, 3.1, 3.3, tablas 1, 2, 3, 4, 6, 7, 9 y 10 y anexos. |
| Extensión | 42 páginas físicas (37 en la versión anterior). Se recortaron párrafos redundantes de 11.3, 11.8 y 11.10. |

## 6. Pendientes

- Autorización de la empresa, fechas reales y envío de las cifras agregadas de la tabla 10.
- Confirmar con los expedientes reales que las actas permiten documentar $y^2$ por servicio. Si no lo permiten, se aplica la contingencia del tiempo hasta confirmar o descartar.
- Designar revisores, fijar el umbral de mejora de interés operativo y verificar el número de familias independientes.
- Completar el tutor guía en `\tutor`.
