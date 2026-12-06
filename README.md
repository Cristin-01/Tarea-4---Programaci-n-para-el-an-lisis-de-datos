# Tarea-4---Programaci-n-para-el-an-lisis-de-datos
# Análisis de rotación laboral – IBM HR Analytics Employee Attrition & Performance

**Dashboard interactivo en Streamlit** · Tarea 4 del curso Programación para el análisis de datos – UNAD.

## Descripción

Este proyecto presenta un dashboard interactivo desarrollado en Streamlit, a partir del análisis exploratorio de datos (EDA) del conjunto de datos público **IBM HR Analytics Employee Attrition & Performance**, que contiene información de 1.470 empleados y 35 variables relacionadas con sus características laborales y personales.

El conjunto de datos incluye información como edad, departamento, nivel del cargo, ingresos mensuales, antigüedad laboral, satisfacción y situación de permanencia en la organización (Attrition).

El propósito del análisis es identificar características y patrones asociados con la rotación laboral, comparar las condiciones de los empleados que permanecieron en la empresa con las de quienes salieron y comunicar los resultados mediante visualizaciones e interpretaciones comprensibles para una audiencia no especializada.

El dashboard permite explorar los datos mediante filtros interactivos por situación laboral, departamento y rango de edad. Además, presenta métricas, tablas de datos, visualizaciones, validación estadística y una sección de hallazgos con recomendaciones.

## Características del dashboard

La aplicación está organizada en cuatro secciones principales:

1. **Exploración:** presenta las métricas generales, una vista previa de los registros y estadísticas descriptivas de las variables numéricas.
2. **Visualizaciones:** contiene gráficos para analizar la distribución de empleados por departamento, la rotación laboral, los ingresos mensuales, la relación entre nivel del cargo e ingresos y las relaciones entre variables.
3. **Validación estadística:** compara los ingresos mensuales promedio de quienes permanecieron y quienes salieron de la organización mediante una prueba t de Welch. Presenta el estadístico de prueba, el valor p y su interpretación.
4. **Hallazgos:** comunica los principales resultados del análisis mediante indicadores, gráficos de permanencia y salida por departamento, interpretaciones y recomendaciones.

## Filtros interactivos

El dashboard cuenta con un panel lateral que permite seleccionar:

- **Situación laboral:** todos los empleados, quienes permanecieron o quienes salieron.
- **Departamento:** permite seleccionar un departamento específico o consultar todos.
- **Rango de edad:** permite delimitar las edades de los empleados incluidos en el análisis.

Las métricas, tablas, gráficos e interpretaciones se actualizan dinámicamente de acuerdo con los filtros seleccionados.

## Hallazgos principales

1. De los 1.470 empleados analizados, 237 abandonaron la organización, lo que representa aproximadamente el 16,12 % del total.
2. Los empleados que permanecieron en la empresa registraron un ingreso mensual promedio de aproximadamente $6.832,74, mientras que quienes salieron presentaron un promedio de $4.787,09.
3. La comparación de ingresos mediante una prueba t de Welch identificó una diferencia estadísticamente significativa entre ambos grupos (t = 7,4826; p < 0,001).
4. Se identificaron relaciones entre variables laborales, como el nivel del cargo y los ingresos mensuales, que permiten explorar diferencias en las condiciones de los empleados.

Estos resultados permiten reconocer patrones relacionados con la rotación laboral, pero no demuestran que una característica específica sea la causa directa de la salida de los empleados.

## Captura del dashboard

[Consultar la aplicación publicada en Streamlit](https://tarea-4---programaci-n-para-el-an-lisis-de-datos-jjw394t4zcjqt.streamlit.app/)
<img width="1916" height="878" alt="image" src="https://github.com/user-attachments/assets/d5d772b6-0bc0-4d7c-9c06-3723a74fdeb1" />


## Dashboard publicado

[https://tarea-4---programaci-n-para-el-an-lisis-de-datos-jjw394t4zcjqt.streamlit.app/](https://tarea-4---programaci-n-para-el-an-lisis-de-datos-jjw394t4zcjqt.streamlit.app/)

## Tecnologías utilizadas

- **Python:** lenguaje de programación.
- **Streamlit:** desarrollo del dashboard interactivo.
- **Pandas:** manipulación y análisis de datos.
- **NumPy:** operaciones numéricas.
- **Matplotlib:** elaboración de gráficos.
- **Seaborn:** visualización y exploración de datos.
- **SciPy:** aplicación de pruebas estadísticas.

## Instalación y ejecución local

1. Instalar Python 3.10 o superior desde [https://www.python.org](https://www.python.org).

2. Descargar o clonar este repositorio y abrir una terminal en la carpeta del proyecto.

3. Instalar las dependencias necesarias:

   ```bash
   pip install -r requirements.txt
   ```

4. Ejecutar la aplicación:

   ```bash
   streamlit run app.py
   ```

5. Abrir en el navegador la dirección:

   [http://localhost:8501](http://localhost:8501)

## Estructura del repositorio

```text
Tarea-4---Programacion-para-el-analisis-de-datos/
│
├── app.py
├── Dataset.csv
├── requirements.txt
├── Requerimientos.txt
└── README.md
```

## Fuente de datos

IBM HR Analytics Employee Attrition & Performance.

Dataset disponible en Kaggle:

[IBM HR Analytics Employee Attrition & Performance](https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset)

## Autoría académica

Proyecto desarrollado como parte de la Tarea 4 del curso **Programación para el análisis de datos**, de la especialización en Ciencia de Datos y Análatica ofertado por la Universidad Nacional Abierta y a Distancia (UNAD).

