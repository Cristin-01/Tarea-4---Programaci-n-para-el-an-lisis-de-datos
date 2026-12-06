
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st
from scipy import stats

# Configuración general de la aplicación
st.set_page_config(
    page_title="Análisis de rotación laboral",
    page_icon="📊",
    layout="wide"
)

# Estilo visual
st.markdown("""
    <style>
    .stApp {
        background-color: #FFFFFF;
    }

    [data-testid="stSidebar"] {
        background-color: #FFF7FA;
    }

    h1, h2, h3 {
        color: #80163F;
    }

    </style>
""", unsafe_allow_html=True)

# Carga del dataset
RUTA_DATOS = Path(__file__).parent / "Dataset.csv"

@st.cache_data
def cargar_datos():
    return pd.read_csv(RUTA_DATOS)

df = cargar_datos()

# --------------------------------------------------
# ENCABEZADO DEL DASHBOARD
# --------------------------------------------------

st.title("Análisis de rotación laboral")
st.markdown("""
Este dashboard presenta un análisis de la rotación de empleados
a partir del conjunto de datos IBM HR Analytics.

El propósito es identificar características y patrones asociados
con la salida de los colaboradores de la organización.
""")

st.divider()

# --------------------------------------------------
# MÉTRICAS GENERALES
# --------------------------------------------------

total_empleados = len(df)
empleados_activos = (df["Attrition"] == "No").sum()
empleados_salieron = (df["Attrition"] == "Yes").sum()
porcentaje_rotacion = (empleados_salieron / total_empleados) * 100
edad_promedio = df["Age"].mean()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total de empleados", f"{total_empleados:,}")
col2.metric("Empleados activos", f"{empleados_activos:,}")
col3.metric("Empleados que salieron", f"{empleados_salieron:,}")
col4.metric("Rotación laboral", f"{porcentaje_rotacion:.2f}%")

st.caption(f"Edad promedio de los empleados: {edad_promedio:.1f} años")


# --------------------------------------------------
# FILTROS INTERACTIVOS
# --------------------------------------------------

st.sidebar.title("Filtros de análisis")
st.sidebar.markdown("Selecciona los criterios para explorar los datos.")

# Filtro por rotación laboral
opciones_rotacion = ["Todos"] + sorted(df["Attrition"].dropna().unique().tolist())

filtro_rotacion = st.sidebar.selectbox(
    "Estado de rotación",
    opciones_rotacion
)

# Filtro por departamento
opciones_departamento = ["Todos"] + sorted(df["Department"].dropna().unique().tolist())

filtro_departamento = st.sidebar.selectbox(
    "Departamento",
    opciones_departamento
)

# Filtro por edad
edad_min = int(df["Age"].min())
edad_max = int(df["Age"].max())

rango_edad = st.sidebar.slider(
    "Rango de edad",
    min_value=edad_min,
    max_value=edad_max,
    value=(edad_min, edad_max)
)

# Aplicar filtros
df_filtrado = df.copy()

if filtro_rotacion != "Todos":
    df_filtrado = df_filtrado[
        df_filtrado["Attrition"] == filtro_rotacion
    ]

if filtro_departamento != "Todos":
    df_filtrado = df_filtrado[
        df_filtrado["Department"] == filtro_departamento
    ]

df_filtrado = df_filtrado[
    df_filtrado["Age"].between(rango_edad[0], rango_edad[1])
]

st.sidebar.divider()
st.sidebar.write(f"Registros encontrados: **{len(df_filtrado)}**")


# --------------------------------------------------
# ORGANIZACIÓN DEL DASHBOARD EN PESTAÑAS
# --------------------------------------------------

tab_exploracion, tab_visualizaciones, tab_validacion, tab_hallazgos = st.tabs([
    "Exploración",
    "Visualizaciones",
    "Validación estadística",
    "Hallazgos"
])

# --------------------------------------------------
# PESTAÑA 1: EXPLORACIÓN DE DATOS
# --------------------------------------------------

with tab_exploracion:

    st.header("Exploración de los datos")

    st.markdown("""
    En esta sección se presenta una vista general de los registros
    de empleados, considerando los filtros seleccionados.
    """)

    # Dimensiones de los datos
    col1, col2, col3 = st.columns(3)

    col1.metric("Registros", f"{len(df_filtrado):,}")
    col2.metric("Variables", f"{df_filtrado.shape[1]}")
    col3.metric(
        "Departamentos",
        f"{df_filtrado['Department'].nunique()}"
        if not df_filtrado.empty else "0"
    )

    st.subheader("Vista previa del dataset")

    st.dataframe(
        df_filtrado.head(20),
        use_container_width=True
    )

    st.subheader("Estadísticas descriptivas")

    columnas_numericas = df_filtrado.select_dtypes(
        include="number"
    ).columns

    st.dataframe(
        df_filtrado[columnas_numericas].describe().round(2),
        use_container_width=True
    )

