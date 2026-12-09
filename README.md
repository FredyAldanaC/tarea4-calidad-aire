# Monitoreo de la Calidad del Aire en Colombia (IDEAM) — Dashboard Interactivo

Aplicación web interactiva desarrollada en **Streamlit** para comunicar los resultados del Análisis Exploratorio de Datos (EDA) realizado sobre los registros históricos de calidad del aire en Colombia publicados por el **IDEAM** a través del portal de Datos Abiertos (`datos.gov.co`).

Este tablero permite explorar de forma visual e intuitiva el comportamiento de distintos contaminantes atmosféricos por departamento, municipio, tipo de estación y período anual, facilitando la interpretación de los datos para tomadores de decisiones y público general.

## Enlace al Dashboard Publicado
* **Aplicación en vivo (Streamlit Community Cloud):** `[https://tarea4-calidad-aire.streamlit.app/](https://tarea4-calidad-aire.streamlit.app/)`

## Vista Previa del Dashboard
[https://github.com/FredyAldanaC/tarea4-calidad-aire](https://github.com/FredyAldanaC/tarea4-calidad-aire)

## Hallazgos Principales
* **Concentración territorial:** La mayor densidad de estaciones y los promedios más altos de material particulado se ubican en la región Andina y en grandes centros urbanos, mientras varios departamentos periféricos presentan monitoreo intermitente.
* **Episodios críticos frente a promedios habituales:** Aunque la mayoría de mediciones diarias se mantienen en rangos moderados, se registran picos aislados muy elevados que disparan los promedios anuales en zonas puntuales.
* **Diferencias según el entorno de monitoreo:** Las pruebas estadísticas confirman variaciones consistentes entre estaciones permanentes (fijas) y temporales (indicativas), orientando la focalización de alertas tempranas y control de emisiones.

## Estructura del Repositorio
* `app.py`: Código fuente principal de la aplicación en Streamlit.
* `calidad_aire_colombia.csv`: Conjunto de datos limpio de Calidad del Aire en Colombia (IDEAM).
* `requirements.txt`: Dependencias de Python necesarias para ejecutar la aplicación.
* `README.md`: Documentación general del proyecto.

## Ejecución Local
1. Clonar o descargar este repositorio en su equipo.
2. Instalar las dependencias ejecutando en la terminal:
   ```bash
   pip install -r requirements.txt

## Autor
**Estudiante:** Fredy Geovanni Aldana Castro

**Curso:** Programación para el Análisis de Datos (Código: 203008069)

**Universidad:** Universidad Nacional Abierta y a Distancia (UNAD)

**Fecha:** Diciembre de 2026