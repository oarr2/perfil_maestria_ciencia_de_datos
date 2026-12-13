# Perfil de tesis de maestría

El texto está en [main.tex](main.tex) y la versión de lectura en [main.pdf](main.pdf). El [reporte de correcciones](REPORTE_CORRECCIONES.md) es interno. La bibliografía se mantiene en [biblio.bib](biblio.bib) con natbib, BibTeX y el estilo local [apalike-es.bst](apalike-es.bst). Es una copia de `apalike.bst` con las cadenas fijas en español («y», «ed.», «pp.», «cap.», «En», «(eds.)»).

## Compilación

Desde `perfil_tesis/`, con pdfLaTeX, BibTeX y latexmk disponibles, ejecutar

```bash
TEXMFVAR="$(pwd)/.texmf-var" LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8 latexmk -pdf main.tex
```

Se necesitan `Umsa-logo.jpg`, `biblio.bib`, `apalike-es.bst` y `diagnostico/resumen.tex`. Para compilar en un directorio limpio basta con copiar esos recursos respetando las rutas y añadir `main.tex`. Se emplean Latin Modern, babel en español, microtype, geometry, natbib, amsmath, amssymb, graphicx, booktabs, array, tabularx, float, url e hyperref. No se requiere Biber. Los archivos auxiliares de compilaciones antiguas almacenados en Git no son fuentes del perfil.

Con `babel[provide=*,spanish]`, la división silábica depende de que estén instalados los patrones españoles. En TinyTeX sin el paquete `hyphen-spanish`, babel usa otros patrones y aparecen cortes como «de-spliegue». El preámbulo fija excepciones con `\babelhyphenation` para los términos frecuentes. Aun así, conviene instalar los patrones con `tlmgr install hyphen-spanish`.

## Ejemplos cuantitativos

Los casos forman un escenario ilustrativo. Son ficticios y no contienen datos de la empresa. La tabla de la sección 3.1 se incorpora desde un archivo generado e incluido en el repositorio. Python solo es necesario para comprobar o reconstruir los ejemplos.

```bash
python3 diagnostico/ejemplos.py --check
```

El [diccionario del diagnóstico](diagnostico/README.md) documenta los campos, los cálculos y cómo regenerarlos. No se deben usar los ejemplos para ajustar modelos ni estimar un efecto empírico.

## Antes de la presentación institucional

- Completar el tutor guía en `\tutor` y confirmar la gestión de portada y las fechas del programa.
- Obtener autorización, definir retención y anonimización, revisar la cobertura real de cada fuente y acordar el acceso de los revisores.
- Confirmar la viabilidad de las dos respuestas (los tres grados del papel causal y la intervención por servicio en las actas), el volumen de familias independientes y los parámetros operativos propuestos antes de la prueba.
- Solicitar las cifras agregadas de la tabla 10 del anexo A y reemplazar con ellas los valores ilustrativos de la tabla 1.
- Verificar los metadatos originales de las referencias en los catálogos editoriales según el reporte de correcciones.
