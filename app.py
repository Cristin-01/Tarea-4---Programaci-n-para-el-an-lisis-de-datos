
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
# Limpiar nombres de columnas
df.columns = df.columns.str.strip()


# Verificar estructura del dataset
st.subheader("Diagnóstico del dataset")

st.write("Dimensiones del dataset:", df.shape)

st.write("Listado completo de columnas:")

st.code("\n".join(df.columns.astype(str).tolist()))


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

# --------------------------------------------------
# PESTAÑA 2: VISUALIZACIONES
# --------------------------------------------------

with tab_visualizaciones:

    st.header("Visualizaciones del análisis exploratorio")

    st.markdown("""
    Los siguientes gráficos permiten identificar patrones en la
    distribución de los empleados, sus ingresos y el abandono laboral.
    Las visualizaciones se actualizan según los filtros seleccionados.
    """)

    if df_filtrado.empty:
        st.warning("No hay registros disponibles para los filtros seleccionados.")

    else:

        # 1. Distribución de empleados por departamento
        st.subheader("1. Distribución de empleados por departamento")

        fig, ax = plt.subplots(figsize=(8, 4))

        sns.countplot(
            data=df_filtrado,
            x="Department",
            color="#E75480",
            ax=ax
        )

        ax.set_title("Distribución de empleados por departamento")
        ax.set_xlabel("Departamento")
        ax.set_ylabel("Número de empleados")
        plt.tight_layout()

        st.pyplot(fig)
        plt.close(fig)

        # 2. Proporción de empleados según abandono laboral
        st.subheader("2. Proporción de empleados según abandono laboral")

        conteo = df_filtrado["Attrition"].value_counts()

        fig, ax = plt.subplots(figsize=(6, 5))

        ax.pie(
            conteo,
            labels=conteo.index,
            autopct="%1.1f%%",
            colors=["#E75480", "#F7A1C4"],
            startangle=90
        )

        ax.set_title("Proporción de empleados según abandono laboral")

        st.pyplot(fig)
        plt.close(fig)
        
       
        # 3. Distribución de ingresos mensuales
        st.subheader("3. Distribución de los ingresos mensuales")

        ingresos = pd.to_numeric(
            df_filtrado["MonthlyIncome"],
            errors="coerce"
        ).dropna()

        fig, ax = plt.subplots(figsize=(8, 4))

        sns.boxplot(
            x=ingresos,
            color="#E75480",
            ax=ax
        )

        ax.set_title("Distribución de los ingresos mensuales")
        ax.set_xlabel("Ingreso mensual")
        plt.tight_layout()

        st.pyplot(fig)
        plt.close(fig)

        # 4. Relación entre nivel del cargo e ingreso mensual
        st.subheader("4. Nivel del cargo e ingreso mensual")

        fig, ax = plt.subplots(figsize=(8, 4))

        sns.scatterplot(
            data=df_filtrado,
            x="JobLevel",
            y="MonthlyIncome",
            color="#D94683",
            alpha=0.6,
            ax=ax
        )

        ax.set_title("Relación entre nivel del cargo e ingreso mensual")
        ax.set_xlabel("Nivel del cargo")
        ax.set_ylabel("Ingreso mensual")
        plt.tight_layout()

        st.pyplot(fig)
        plt.close(fig)


        # 5. Abandono laboral según departamento
        st.subheader("5. Abandono laboral según departamento")

        fig, ax = plt.subplots(figsize=(8, 4))

        sns.countplot(
            data=df_filtrado,
            x="Department",
            hue="Attrition",
            palette=["#F7A1C4", "#B83280"],
            ax=ax
        )

        ax.set_title("Abandono laboral según departamento")
        ax.set_xlabel("Departamento")
        ax.set_ylabel("Cantidad de empleados")
        ax.legend(title="Rotación")
        plt.tight_layout()

        st.pyplot(fig)
        plt.close(fig)

        # 6. Matriz de correlación
        st.subheader("6. Matriz de correlación de variables numéricas")

        columnas_excluir = [
            "EmployeeNumber",
            "EmployeeCount",
            "StandardHours"
        ]

        df_correlacion = df_filtrado.select_dtypes(
            include="number"
        ).drop(
            columns=columnas_excluir,
            errors="ignore"
        )

        matriz_heatmap = df_correlacion.corr()

        fig, ax = plt.subplots(figsize=(13, 9))

        sns.heatmap(
            matriz_heatmap,
            annot=True,
            fmt=".2f",
            cmap="RdPu",
            center=0,
            vmin=-1,
            vmax=1,
            linewidths=0.5,
            linecolor="white",
            annot_kws={"size": 7},
            cbar_kws={"label": "Coeficiente de correlación"},
            ax=ax
        )

        ax.set_title(
            "Matriz de correlación de variables numéricas",
            color="#AD1457",
            fontweight="bold"
        )

        plt.tight_layout()

        st.pyplot(fig)
        plt.close(fig)

# --------------------------------------------------
# PESTAÑA 3: VALIDACIÓN ESTADÍSTICA
# --------------------------------------------------

with tab_validacion:

    st.header("Validación estadística")

    st.markdown("""
    En esta sección se compara el ingreso mensual de los empleados
    que permanecen en la empresa y aquellos que abandonaron la organización.
    Para ello se utiliza una prueba t para muestras independientes.
    """)

    # Separar los ingresos según el estado de rotación
    ingresos_no = df.loc[
        df["Attrition"] == "No", "MonthlyIncome"
    ].dropna()

    ingresos_si = df.loc[
        df["Attrition"] == "Yes", "MonthlyIncome"
    ].dropna()

    # Aplicar prueba t de muestras independientes
    resultado_t = stats.ttest_ind(
        ingresos_no,
        ingresos_si,
        equal_var=False
    )

    estadistico_t = resultado_t.statistic
    valor_p = resultado_t.pvalue

    # Mostrar promedios
    col1, col2 = st.columns(2)

    col1.metric(
        "Ingreso promedio - Empleados activos",
        f"${ingresos_no.mean():,.2f}"
    )

    col2.metric(
        "Ingreso promedio - Empleados que salieron",
        f"${ingresos_si.mean():,.2f}"
    )

    st.divider()

    # Resultados de la prueba
    st.subheader("Resultados de la prueba t")

    col1, col2 = st.columns(2)

    col1.metric("Estadístico t", f"{estadistico_t:.4f}")
    col2.metric("Valor p", f"{valor_p:.4e}")

    # Interpretación estadística
    st.subheader("Interpretación")

    if valor_p < 0.05:
        st.success("""
        Se rechaza la hipótesis nula. Existe evidencia estadística
        de una diferencia significativa entre los ingresos mensuales
        de los empleados que permanecen en la empresa y los que salen.
        """)
    else:
        st.info("""
        No se rechaza la hipótesis nula. No se encuentra evidencia
        estadística suficiente para afirmar que existe una diferencia
        entre los ingresos mensuales de ambos grupos.
        """)

    st.caption(
        "Nivel de significancia utilizado: 0.05. "
        "La prueba evalúa diferencias entre grupos, no causalidad."
    )

# --------------------------------------------------
# PESTAÑA 4: HALLAZGOS
# --------------------------------------------------

with tab_hallazgos:

    st.header("Principales hallazgos")

    st.markdown("""
    A partir del análisis exploratorio del conjunto de datos
    IBM HR Analytics, se identificaron los siguientes patrones
    relacionados con la rotación laboral.
    """)

    # Cifras generales del dataset
    total = len(df)
    salidas = (df["Attrition"] == "Yes").sum()
    porcentaje_salidas = (salidas / total) * 100

    # Ingresos promedio por grupo
    ingreso_activos = df.loc[
        df["Attrition"] == "No", "MonthlyIncome"
    ].mean()

    ingreso_salidas = df.loc[
        df["Attrition"] == "Yes", "MonthlyIncome"
    ].mean()

    # Antigüedad promedio por grupo
    antiguedad_activos = df.loc[
        df["Attrition"] == "No", "YearsAtCompany"
    ].mean()

    antiguedad_salidas = df.loc[
        df["Attrition"] == "Yes", "YearsAtCompany"
    ].mean()

    st.subheader("1. Comportamiento de la rotación")

    st.write(
        f"De los {total:,} empleados analizados, "
        f"{salidas:,} abandonaron la organización, "
        f"lo que representa el {porcentaje_salidas:.2f}% "
        "del total de registros."
    )

    st.subheader("2. Diferencias en los ingresos")

    st.write(
        f"Los empleados que permanecen en la empresa presentan "
        f"un ingreso mensual promedio de ${ingreso_activos:,.2f}, "
        f"mientras que quienes abandonaron la organización "
        f"registran un promedio de ${ingreso_salidas:,.2f}."
    )

    st.subheader("3. Antigüedad en la organización")

    st.write(
        f"Los empleados activos tienen una antigüedad promedio "
        f"de {antiguedad_activos:.2f} años, frente a "
        f"{antiguedad_salidas:.2f} años de quienes salieron."
    )

    st.subheader("4. Relación entre nivel del cargo e ingresos")

    correlacion = df[
        ["JobLevel", "MonthlyIncome"]
    ].corr().iloc[0, 1]

    st.write(
        f"La correlación entre el nivel del cargo y el ingreso "
        f"mensual es de {correlacion:.3f}, lo que refleja "
        "una asociación positiva entre ambas variables."
    )

    st.divider()

    st.subheader("Conclusión general")

    st.markdown("""
    Los resultados muestran diferencias entre los empleados que
    permanecen en la organización y aquellos que la abandonan,
    especialmente en los ingresos mensuales y la antigüedad laboral.

    Estos hallazgos permiten identificar características asociadas
    con la rotación y pueden servir como punto de partida para que
    la organización profundice en sus estrategias de retención
    del talento humano.

    Es importante aclarar que las asociaciones observadas no
    demuestran por sí mismas relaciones de causalidad.
    """)

