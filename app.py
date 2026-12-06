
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

