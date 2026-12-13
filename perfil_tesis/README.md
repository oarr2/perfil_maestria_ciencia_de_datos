# Perfil de tesis de maestría

[Abrir el perfil en PDF](main.pdf) · [Fuente LaTeX](main.tex) · [Reporte interno](REPORTE_CORRECCIONES.md) · [Indicadores agregados](diagnostico/operacional/indicadores.json)

**Aporte de los eventos de despliegue a la calidad del ranking de causas raíz con respuesta multivariante y telemetría de microservicios**. Oscar Antonio Rondo Rodríguez, Maestría en Ciencia y Análisis de Datos, UMSA.

El diagnóstico de la sección 3.1 describe 192 incidentes de abril a diciembre de 2025. El estudio predictivo está propuesto. El campo `recovery_intervention` se describe como marca registrada `Z`. Falta evidenciar el efecto de cada acción y la ausencia documentada de efecto para adjudicar la segunda respuesta. Los 155 incidentes que pasan los controles iniciales requieren revisión adicional.

## Compilar el perfil

Desde la raíz del repositorio, con pdfLaTeX, BibTeX y latexmk instalados, ejecutar

```bash
cd perfil_tesis
TEXMFVAR="$(pwd)/.texmf-var" \
LC_ALL=en_US.UTF-8 \
LANG=en_US.UTF-8 \
latexmk -pdf main.tex
```

El PDF se puede reconstruir sin Python ni acceso a los CSV. Para una compilación limpia, copiar a una carpeta temporal los siguientes recursos conservando su estructura y ejecutar allí la última orden.

- `main.tex`, `Umsa-logo.jpg`, `biblio.bib` y el estilo local `apalike-es.bst`.
- `diagnostico/operacional/resumen.tex`, `frecuencia.pdf` y `tiempos.pdf`, los tres dentro de `diagnostico/operacional/`.

Los archivos auxiliares antiguos del repositorio no son fuentes. La compilación usa Latin Modern, babel en español, microtype, geometry, pdflscape, natbib, amsmath, amssymb, graphicx, booktabs, array, tabularx, float, url e hyperref. Se recomienda instalar los patrones `hyphen-spanish`. El preámbulo también especifica excepciones de división silábica para los términos más frecuentes. La portada conserva la gestión existente y el tutor pendiente de confirmación.

## Recalcular y comprobar

Los comandos siguientes parten de `perfil_tesis/`. Se usó Python 3.12 en Linux. El archivo de dependencias incluye las bibliotecas de comprobación de modelos. LightGBM puede requerir la biblioteca OpenMP del sistema (`libgomp1` en Debian).

```bash
python3 -m venv /tmp/venv-perfil-umsa
. /tmp/venv-perfil-umsa/bin/activate
python3 -m pip install -r diagnostico/requirements.txt
python3 -B diagnostico/analizar.py --check
python3 -B diagnostico/pruebas.py -v
python3 -B diagnostico/comprobar_modelos.py
```

El análisis requiere los cuatro CSV originales en `../datos_anonimizados/`. El [diccionario y las reglas del diagnóstico](diagnostico/README.md) describen las uniones y los denominadores. Con `--check` se calculan todos los productos en una carpeta temporal y se cotejan byte a byte. El renderizado de las figuras puede variar entre sistemas, fuentes o versiones. Revisar primero las diferencias del JSON y de las tablas antes de actualizar archivos. Para **regenerar** los cuatro productos agregados y después compilar, ejecutar

```bash
python3 -B diagnostico/analizar.py
TEXMFVAR="$(pwd)/.texmf-var" LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8 latexmk -pdf main.tex
```

`pruebas.py` comprueba el cálculo de NDCG@3, el ejemplo E01, la puntuación del bosque y los extremos de la ventana. `comprobar_modelos.py` usa listas inventadas para comprobar las interfaces y nunca consulta los registros. Las aserciones deben estar activas. Opcionalmente, `python3 -B diagnostico/ejemplos.py --check` coteja los antiguos guiones ficticios y sus resultados históricos por separado. Ningún resumen de esos guiones se importa en el perfil.

## Configuración metodológica

El contraste principal estima la media por incidente de las diferencias de NDCG@3 entre `LM_DEPLOY` y `LM_BASE`. Las cuatro configuraciones compartirán el inventario, el corte de disponibilidad y las particiones. Los casos de cada incidente se mantendrán juntos. Los empates de puntuación se resolverán ordenando por código ascendente preestablecido para las cuatro listas. El cálculo externo de evaluación respetará ese desempate y excluirá los ideales nulos por dimensión, informando cada denominador.

Para LightGBM 4.7.0 se usará `LGBMRanker` con un grupo por incidente y etiquetas enteras `r = 2*y1 + y2` una vez corroboradas. La [prueba de la biblioteca](diagnostico/comprobar_modelos.py) comprueba la métrica nativa con una lista de orden conocido. Se configuraron los siguientes argumentos.

```python
parametros = dict(
    objective="lambdarank", metric="ndcg",
    label_gain=[0, 1, 2, 3, 4, 5],
    lambdarank_truncation_level=3, lambdarank_norm=False,
    sigmoid=1.0,
)
eval_at = [3]  # Argumento de fit para la evaluación
```

`eval_at` fija los cortes de la métrica. El truncamiento controla qué pares se consideran para el aprendizaje. Se fijó en tres y se desactivó la normalización adicional para que la expresión por pares del perfil refleje esta parametrización. El descuento del segundo puesto de un par se conserva aunque el puesto exceda tres. Esta ponderación de entrenamiento puede diferir del cambio exacto de NDCG@3.

`RF_BASE` y `RF_DEPLOY` usarán un `RandomForestClassifier` de scikit-learn 1.8.0 con dos columnas de respuesta y particiones compartidas. Se alinearán las columnas de `predict_proba` con las clases de cada salida. La puntuación `2 E[Y1] + P(Y2=1)` equivale a la ganancia lineal esperada sin suponer independencia. El cálculo secundario usa ganancias causales `[0, 1, 3]` y de intervención `[0, 1]`.

## Pendientes antes del modelado

- Acordar permisos, custodia, retención y alcance de divulgación. Verificar cobertura, extracción y anonimización con la fuente.
- Corroborar ambas respuestas con respaldos por servicio y revisores técnicos. Identificar el tipo de acción si se evalúa la sensibilidad a reversiones.
- Obtener trazas y marcas de disponibilidad, reconstruir candidatos y descartar filtraciones de información posterior a la detección.
- Delimitar familias, verificar el soporte temporal y fijar el umbral operativo antes de la prueba. Si el respaldo es insuficiente se ampliarán las fuentes y se aplazará la inferencia.
- Completar el cotejo bibliográfico externo y confirmar tutor y datos administrativos antes de la presentación institucional.
