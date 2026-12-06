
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
