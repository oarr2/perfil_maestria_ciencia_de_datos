# Perfil de tesis

Archivo principal: `main.tex`.

## Compilacion

Desde este directorio:

```bash
TEXMFVAR="$(pwd)/.texmf-var" LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8 latexmk -pdf main.tex
```

La plantilla usa `natbib` con `apalike`, por lo que `latexmk` ejecuta BibTeX cuando corresponde. Dependencias principales: `pdflatex`, `bibtex`, `natbib`, `babel` con idioma espanol, `geometry`, `graphicx`, `tabularx`, `booktabs`, `lscape`, `hyperref` y `url`. Se usa `babel` con `provide=*` porque la instalacion local de TinyTeX no incluye `spanish.ldf` clasico. El interlineado 1.5 se fija con `\baselinestretch` para evitar depender de `setspace`, que no esta instalado localmente. Las tablas usan `\raggedright` estandar en vez de `ragged2e`.

## Informacion pendiente

Reemplazar en `main.tex`:

- `[NOMBRE DEL ESTUDIANTE]`
- `[NOMBRE DEL TUTOR]`
- Gestion institucional si no corresponde a `2026`
- Fechas administrativas oficiales del programa
- Linea de investigacion, tribunal u otros datos si la carrera los solicita
- Confirmacion de autorizacion para usar datos reales anonimizados del sistema de reservas
- Criterios finales de anonimización y lista de campos permitidos para el analisis
- Respaldo disponible para cada incidente: ticket, postmortem, registro de despliegue o reporte operativo

## Observaciones bibliograficas

La plantilla oficial del perfil usa `natbib` y `apalike`. Existe en el directorio fuente un ejemplo separado de bibliografia ISO 690 con `biblatex`, pero no fue adoptado para no cambiar el sistema bibliografico de la plantilla principal. No quedaron referencias marcadas como pendientes de verificacion.
