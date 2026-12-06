
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st
import numpy as np
from scipy import stats

# --------------------------------------------------
# ENCABEZADO DEL DASHBOARD
# --------------------------------------------------

st.title("Análisis de rotación laboral – IBM HR Analytics Employee Attrition & Performance")

st.markdown("""
Este dashboard presenta un análisis de la rotación de empleados
a partir del conjunto de datos IBM HR Analytics.

El propósito es identificar características y patrones asociados
con la salida de los colaboradores de la organización.
""")

st.divider()

# Estilo visual
PALETA = {
    "fondo": "#FFFFFF",
    "fondo_lateral": "#FFF5F9",
    "rosa_claro": "#F8BBD0",
    "rosa_medio": "#EC407A",
    "fucsia": "#D81B60",
    "fucsia_oscuro": "#880E4F"
}

st.markdown(f"""
<style>
.stApp {{
    background-color: {PALETA["fondo"]};
}}

[data-testid="stSidebar"] {{
    background-color: {PALETA["fondo_lateral"]};
}}

h1, h2, h3 {{
    color: {PALETA["fucsia_oscuro"]};
}}

button[data-baseweb="tab"] {{
    color: {PALETA["fucsia_oscuro"]};
}}

button[data-baseweb="tab"][aria-selected="true"] {{
    color: {PALETA["fucsia"]};
    border-bottom-color: {PALETA["fucsia"]};
}}

[data-testid="stMetricValue"] {{
    color: {PALETA["fucsia_oscuro"]};
}}

[data-testid="stMetric"] {{
    background-color: {PALETA["fondo_lateral"]};
    border: 1px solid {PALETA["rosa_claro"]};
    padding: 12px;
    border-radius: 10px;
}}

[data-testid="stAlert"] {{
    background-color: #FFF5F9;
    border: 1px solid #F8BBD0;
    border-left: 5px solid #D81B60;
    border-radius: 10px;
}}
</style>
""", unsafe_allow_html=True)


# Carga del dataset
RUTA_DATOS = Path(__file__).parent / "Dataset.csv"

@st.cache_data
def cargar_datos():
    return pd.read_csv(RUTA_DATOS)

try:
    df = cargar_datos()
    df.columns = df.columns.str.strip()

    # Validar las columnas necesarias para el análisis
    columnas_requeridas = [
        "Department",
        "Age",
        "MonthlyIncome",
        "Attrition",
        "JobLevel"
    ]

    columnas_faltantes = [
        columna for columna in columnas_requeridas
        if columna not in df.columns
    ]

    if columnas_faltantes:
        st.error(
            f"El archivo no contiene las siguientes columnas: "
            f"{', '.join(columnas_faltantes)}"
        )
        st.stop()

    # Convertir las variables numéricas
    columnas_numericas = [
        "Age",
        "MonthlyIncome",
        "JobLevel"
    ]

    for columna in columnas_numericas:
        df[columna] = pd.to_numeric(
            df[columna], errors="coerce"
        )

    # Validar valores faltantes en las variables principales
    columnas_validar = [
        "Department",
        "Age",
        "MonthlyIncome",
        "Attrition",
        "JobLevel"
    ]

    valores_faltantes = df[columnas_validar].isnull().sum()

    if valores_faltantes.sum() > 0:
        st.warning(
            "Se encontraron valores faltantes en las variables "
            "utilizadas para el análisis."
        )
        st.write(valores_faltantes[valores_faltantes > 0])

except FileNotFoundError:
    st.error("No se encontró el archivo Dataset.csv en el repositorio.")
    st.stop()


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

# Filtro por ingresos
rango_ingresos = st.sidebar.slider(
    "Rango de ingresos mensuales",
    min_value=int(df["MonthlyIncome"].min()),
    max_value=int(df["MonthlyIncome"].max()),
    value=(
        int(df["MonthlyIncome"].min()),
        int(df["MonthlyIncome"].max())
    ),
    step=100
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

df_filtrado = df_filtrado[
    df_filtrado["MonthlyIncome"].between(
        rango_ingresos[0], rango_ingresos[1]
    )
]

st.sidebar.divider()
st.sidebar.write(f"Registros encontrados: **{len(df_filtrado)}**")

# --------------------------------------------------
# MÉTRICAS GENERALES
# --------------------------------------------------

total_empleados = len(df_filtrado)

empleados_activos = (df_filtrado["Attrition"] == "No").sum()
empleados_salieron = (df_filtrado["Attrition"] == "Yes").sum()

porcentaje_rotacion = (
    (empleados_salieron / total_empleados) * 100
    if total_empleados > 0 else 0
)

edad_promedio = (
    df_filtrado["Age"].mean()
    if total_empleados > 0 else 0
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total de empleados", f"{total_empleados:,}")
col2.metric("Empleados activos", f"{empleados_activos:,}")
col3.metric("Empleados que salieron", f"{empleados_salieron:,}")
col4.metric("Rotación laboral", f"{porcentaje_rotacion:.2f}%")

st.caption(f"Edad promedio de los empleados: {edad_promedio:.1f} años")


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

    # Métricas principales según los filtros seleccionados
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Registros encontrados", f"{len(df_filtrado):,}")
    col2.metric("Variables", f"{df_filtrado.shape[1]}")

    if not df_filtrado.empty:

        ingreso_medio = df_filtrado["MonthlyIncome"].mean()
        desviacion_ingresos = df_filtrado["MonthlyIncome"].std()

        col3.metric("Ingreso mensual medio", f"${ingreso_medio:,.2f}")
        col4.metric("Desviación estándar de ingresos", f"${desviacion_ingresos:,.2f}")

    else:
        col3.metric("Ingreso mensual medio", "Sin datos")
        col4.metric("Desviación estándar de ingresos", "Sin datos")

    # Tabla de registros
    st.subheader("Vista previa del dataset")

    st.dataframe(
        df_filtrado.head(20),
        use_container_width=True
    )

    # Tabla de estadísticas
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
    En esta sección se presentan gráficos que permiten comprender
    cómo se distribuyen los empleados, cómo se comporta la rotación
    laboral y qué relaciones existen entre algunas variables.
    Puedes utilizar los filtros para explorar diferentes grupos
    de trabajadores.
    """)

    if df_filtrado.empty:

        st.warning("No hay registros disponibles para los filtros seleccionados.")

    else:

        # --------------------------------------------------
        # 1. EMPLEADOS POR DEPARTAMENTO
        # --------------------------------------------------

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("1. Empleados por departamento")

            conteo_departamentos = df_filtrado["Department"].value_counts()

            fig, ax = plt.subplots(figsize=(5, 3))

            sns.countplot(
                data=df_filtrado,
                x="Department",
                order=conteo_departamentos.index,
                color=PALETA["rosa_medio"],
                ax=ax
            )

            ax.set_title("Distribución de empleados")
            ax.set_xlabel("Departamento")
            ax.set_ylabel("Cantidad")
            ax.tick_params(axis="x", rotation=15)

            plt.tight_layout()
            st.pyplot(fig, use_container_width=False)
            plt.close(fig)

            departamento_mayor = conteo_departamentos.idxmax()
            cantidad_mayor = conteo_departamentos.max()

            st.markdown(
                f"""
                **¿Qué nos dice este gráfico?**

                Aquí podemos ver cómo se reparten los empleados
                entre los departamentos. En el grupo seleccionado,
                **{departamento_mayor}** es el departamento con más
                trabajadores, con {cantidad_mayor} empleados.

                Esto nos ayuda a entender en qué área se concentra
                una mayor cantidad de personas.
                """
            )

        # --------------------------------------------------
        # 2. PROPORCIÓN DE EMPLEADOS SEGÚN ROTACIÓN
        # --------------------------------------------------

        with col2:

            st.subheader("2. Distribución de la rotación")

            conteo = df_filtrado["Attrition"].value_counts()

            colores = {
                "No": PALETA["rosa_claro"],
                "Yes": PALETA["fucsia"]
            }

            fig, ax = plt.subplots(figsize=(5, 3))

            ax.pie(
                conteo,
                labels=[
                    "Permanecen" if x == "No" else "Salieron"
                    for x in conteo.index
                ],
                autopct="%1.1f%%",
                colors=[colores[x] for x in conteo.index],
                startangle=90,
                textprops={"fontsize": 9}
            )

            ax.set_title("Proporción de empleados")

            plt.tight_layout()
            st.pyplot(fig, use_container_width=False)
            plt.close(fig)

            cantidad_salieron = (df_filtrado["Attrition"] == "Yes").sum()
            total_filtrado = len(df_filtrado)
            porcentaje_salieron = (cantidad_salieron / total_filtrado) * 100

            st.markdown(
                f"""
                **¿Qué nos dice este gráfico?**

                Este gráfico muestra qué parte de los empleados
                continúa trabajando en la empresa y qué parte se fue.

                De los {total_filtrado} empleados seleccionados,
                **{cantidad_salieron} salieron de la organización**,
                lo que representa el {porcentaje_salieron:.2f}%.
                Así podemos observar qué tan frecuente es la salida
                de trabajadores dentro del grupo analizado.
                """
            )
            

        

        st.divider()

        # --------------------------------------------------
        # 3. DISTRIBUCIÓN DE INGRESOS MENSUALES
        # --------------------------------------------------

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("3. Ingresos mensuales")

            ingresos = pd.to_numeric(
                df_filtrado["MonthlyIncome"],
                errors="coerce"
            ).dropna()

            fig, ax = plt.subplots(figsize=(5, 3))

            sns.boxplot(
                x=ingresos,
                color=PALETA["rosa_medio"],
                ax=ax
            )

            ax.set_title("Distribución de los ingresos")
            ax.set_xlabel("Ingreso mensual")

            plt.tight_layout()
            st.pyplot(fig, use_container_width=False)
            plt.close(fig)

            if not ingresos.empty:
                st.markdown(
                    f"""
                      **¿Qué podemos entender de este gráfico?**

                     Este gráfico nos permite conocer cómo son los salarios
                     de los trabajadores. La caja muestra dónde se encuentra
                      la mayor parte de los sueldos, mientras que los puntos
                     que aparecen muy alejados representan salarios que son
                     bastante diferentes de los demás.

                    En el grupo que estamos observando, el sueldo habitual
                    se encuentra alrededor de **${ingresos.median():,.2f}**,
                    y si sumamos todos los salarios y repartimos ese valor
                    por igual entre los trabajadores, a cada uno le
                    corresponderían **${ingresos.mean():,.2f}**.

                      Así podemos tener una idea de cuánto ganan los empleados
                    y qué tan diferentes pueden ser sus salarios.
                    """
                )


        # --------------------------------------------------
        # 4. NIVEL DEL CARGO E INGRESO MENSUAL
        # --------------------------------------------------

        with col2:

            st.subheader("4. Nivel del cargo e ingresos")

            fig, ax = plt.subplots(figsize=(5, 3))

            sns.scatterplot(
                data=df_filtrado,
                x="JobLevel",
                y="MonthlyIncome",
                color=PALETA["fucsia"],
                alpha=0.6,
                s=35,
                ax=ax
            )

            ax.set_title("Nivel del cargo e ingreso mensual")
            ax.set_xlabel("Nivel del cargo")
            ax.set_ylabel("Ingreso mensual")

            plt.tight_layout()
            st.pyplot(fig, use_container_width=False)
            plt.close(fig)

            correlacion_cargo = df_filtrado[
                ["JobLevel", "MonthlyIncome"]
            ].corr().iloc[0, 1]

            if pd.notna(correlacion_cargo):

                if correlacion_cargo >= 0.7:
                    interpretacion_cargo = "una relación positiva fuerte"
                elif correlacion_cargo >= 0.3:
                    interpretacion_cargo = "una relación positiva moderada"
                elif correlacion_cargo > 0:
                    interpretacion_cargo = "una relación positiva débil"
                elif correlacion_cargo <= -0.7:
                    interpretacion_cargo = "una relación negativa fuerte"
                elif correlacion_cargo <= -0.3:
                    interpretacion_cargo = "una relación negativa moderada"
                else:
                    interpretacion_cargo = "una relación débil"

                st.markdown(
                    f"""
                    **¿Qué nos dice este gráfico?**

                    Cada punto representa a un empleado. En la parte
                    horizontal vemos su nivel de cargo y en la vertical
                    cuánto gana al mes.

                    La correlación calculada es **{correlacion_cargo:.3f}**,
                    lo que indica {interpretacion_cargo} entre ambas
                    variables. En otras palabras, podemos observar
                    si los empleados con cargos de mayor nivel suelen
                    tener ingresos más altos.
                    """
                )

        st.divider()

        
        # --------------------------------------------------
        # 5. ROTACIÓN LABORAL POR DEPARTAMENTO
        # --------------------------------------------------

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("5. Rotación por departamento")

            fig, ax = plt.subplots(figsize=(5, 3))

            sns.countplot(
                data=df_filtrado,
                x="Department",
                hue="Attrition",
                hue_order=["No", "Yes"],
                palette={
                    "No": PALETA["rosa_claro"],
                    "Yes": PALETA["fucsia"]
                },
                ax=ax
            )

            ax.set_title("Empleados que permanecen y que salen")
            ax.set_xlabel("Departamento")
            ax.set_ylabel("Cantidad de empleados")
            ax.tick_params(axis="x", rotation=15)
            ax.legend(
                title="Estado",
                labels=["Permanecen", "Salieron"]
            )

            plt.tight_layout()
            st.pyplot(fig, use_container_width=False)
            plt.close(fig)

            salidas_departamento = (
                df_filtrado[df_filtrado["Attrition"] == "Yes"]
                ["Department"]
                .value_counts()
            )

            if not salidas_departamento.empty:

                departamento_mas_salidas = salidas_departamento.idxmax()
                numero_salidas = salidas_departamento.max()

                st.markdown(
                    f"""
                    **¿Qué podemos entender de este gráfico?**

                    Este gráfico compara la cantidad de empleados que
                    permanecen en la empresa con aquellos que se retiraron,
                    según el departamento.

                    En el grupo seleccionado, **{departamento_mas_salidas}**
                    es el departamento que presenta más salidas, con
                    **{numero_salidas} empleados**.

                    Esta información permite identificar en qué áreas
                    se concentran más retiros de trabajadores.
                    """
                )

            else:

                st.markdown(
                    """
                    **¿Qué podemos entender de este gráfico?**

                    En el grupo seleccionado no se registran salidas
                    de empleados. Por eso, podemos observar únicamente
                    a quienes permanecen en la organización.
                    """
                )

        # --------------------------------------------------
        # 6. MATRIZ DE CORRELACIÓN
        # --------------------------------------------------

        with col2:

            st.subheader("6. Relación entre variables")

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

            fig, ax = plt.subplots(figsize=(6, 5))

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
                annot_kws={"size": 6},
                cbar_kws={
                    "label": "Relación entre variables",
                    "shrink": 0.7
                },
                ax=ax
            )

            ax.set_title("Relación entre características de los empleados")
            ax.tick_params(axis="x", labelsize=6, rotation=45)
            ax.tick_params(axis="y", labelsize=6)

            plt.tight_layout()
            st.pyplot(fig, use_container_width=False)
            plt.close(fig)

            # Identificar la relación más fuerte entre variables
            matriz_sin_diagonal = matriz_heatmap.where(
                ~np.eye(len(matriz_heatmap), dtype=bool)
            )

            correlaciones = matriz_sin_diagonal.abs().stack()

            if not correlaciones.empty:

                variable_1, variable_2 = correlaciones.idxmax()

                valor_correlacion = matriz_heatmap.loc[
                    variable_1, variable_2
                ]

                st.markdown(
                    f"""
                    **¿Qué podemos entender de este gráfico?**

                    Este cuadro funciona como un mapa de colores que
                    nos ayuda a descubrir qué características de los
                    empleados suelen cambiar juntas.

                    Los números cercanos a **1** indican que dos
                    características suelen aumentar juntas. Los números
                    cercanos a **-1** indican que cuando una aumenta,
                    la otra suele disminuir. Cuando el número está cerca
                    de **0**, no se observa una tendencia lineal clara.

                    En nuestro análisis, las características que muestran
                    la mayor relación son **{variable_1}** y **{variable_2}**,
                    con un valor de **{valor_correlacion:.3f}**.

                    Esto no significa que una característica sea
                    necesariamente la causa de la otra.
                    """
                )


# --------------------------------------------------
# PESTAÑA 3: COMPARACIÓN DE INGRESOS
# --------------------------------------------------

with tab_validacion:

    st.header("Comparación de los ingresos mensuales")

    st.markdown("""
    En esta sección analizamos si existen diferencias entre los
    ingresos mensuales de las personas que permanecieron en la
    empresa y aquellas que decidieron retirarse.

    El propósito es conocer si ambos grupos recibían ingresos
    similares o si se presentan diferencias que la organización
    debería tener en cuenta.
    """)

    # Separar los ingresos según la situación laboral
    ingresos_no = df_filtrado.loc[
        df_filtrado["Attrition"] == "No", "MonthlyIncome"
    ].dropna()

    ingresos_si = df_filtrado.loc[
        df_filtrado["Attrition"] == "Yes", "MonthlyIncome"
    ].dropna()

    cantidad_no = len(ingresos_no)
    cantidad_si = len(ingresos_si)

    # Calcular ingresos promedio
    ingreso_activos = ingresos_no.mean() if cantidad_no > 0 else 0
    ingreso_salidas = ingresos_si.mean() if cantidad_si > 0 else 0

    # Mostrar ingresos de cada grupo
    st.subheader("¿Cuánto recibían los empleados?")

    col1, col2 = st.columns(2)

    col1.metric(
        "Personas que permanecieron",
        f"${ingreso_activos:,.2f}" if cantidad_no > 0 else "Sin datos"
    )

    col2.metric(
        "Personas que se retiraron",
        f"${ingreso_salidas:,.2f}" if cantidad_si > 0 else "Sin datos"
    )

    st.caption(
        f"Personas que permanecieron: {cantidad_no:,} | "
        f"Personas que se retiraron: {cantidad_si:,}"
    )

    # Comparación de ingresos
    if cantidad_no > 0 and cantidad_si > 0:

        diferencia_ingresos = abs(
            ingreso_activos - ingreso_salidas
        )

        st.info(
            f"""
            **Diferencia entre los ingresos promedio: ${diferencia_ingresos:,.2f}**

            {"Las personas que permanecieron en la empresa recibían, en promedio, un ingreso mensual superior."
            if ingreso_activos > ingreso_salidas else
            "Las personas que se retiraron recibían, en promedio, un ingreso mensual superior."
            if ingreso_activos < ingreso_salidas else
            "Ambos grupos recibían el mismo ingreso mensual promedio."}
            """
        )

        # Gráfico comparativo
        st.subheader("Ingresos mensuales según la situación laboral")

        fig, ax = plt.subplots(figsize=(8, 4))

        categorias = ["Permanecieron", "Se retiraron"]
        promedios = [ingreso_activos, ingreso_salidas]

        barras = ax.bar(
            categorias,
            promedios,
            color=[
                PALETA["rosa_medio"],
                PALETA["fucsia"]
            ]
        )

        ax.set_title("Ingreso mensual promedio de los empleados")
        ax.set_ylabel("Ingreso mensual")
        ax.set_xlabel("Situación laboral")

        ax.yaxis.set_major_formatter(
            plt.FuncFormatter(lambda x, _: f"${x:,.0f}")
        )

        ax.bar_label(
            barras,
            labels=[f"${valor:,.0f}" for valor in promedios],
            padding=3
        )

        sns.despine()
        plt.tight_layout()

        st.pyplot(fig)
        plt.close(fig)

    else:

        st.warning(
            "Para comparar los ingresos necesitamos tener personas "
            "en ambos grupos. Puedes modificar los filtros para "
            "consultar nuevamente."
        )

    st.divider()

    # --------------------------------------------------
    # COMPROBACIÓN DE LAS DIFERENCIAS
    # --------------------------------------------------

    st.subheader("¿La diferencia encontrada es importante?")

    st.markdown("""
    Una diferencia entre dos grupos no siempre significa que exista
    una separación clara entre sus ingresos.

    Por eso, realizamos una comprobación adicional que nos permite
    evaluar si la diferencia encontrada cuenta con suficiente
    respaldo en los datos analizados.
    """)

    st.markdown("#### ¿Qué queremos comprobar?")

    st.write(
        "**Primera posibilidad:** Los ingresos promedio de las "
        "personas que permanecieron y de quienes se retiraron "
        "son similares."
    )

    st.write(
        "**Segunda posibilidad:** Los ingresos promedio de ambos "
        "grupos presentan una diferencia clara."
    )

    st.caption(
        "La comprobación utiliza un margen de referencia del 5 % "
        "para evaluar los resultados."
    )

    if cantidad_no >= 2 and cantidad_si >= 2:

        # Comparación estadística de los dos grupos
        resultado_t = stats.ttest_ind(
            ingresos_no,
            ingresos_si,
            equal_var=False
        )

        estadistico_t = resultado_t.statistic
        valor_p = resultado_t.pvalue

        # Presentar resultados numéricos de la comparación
        st.markdown("#### Resultado de la comparación")

        col1, col2 = st.columns(2)

        col1.metric(
            "Diferencia entre los ingresos",
            f"${diferencia_ingresos:,.2f}"
        )

        col2.metric(
            "Valor de la comprobación",
            f"{valor_p:.4e}" if np.isfinite(valor_p)
            else "No disponible"
        )

        st.caption(
            "La primera cifra muestra cuánto se diferencian los "
            "ingresos promedio. La segunda es un indicador que "
            "permite evaluar si esa diferencia podría explicarse "
            "por variaciones normales en los datos. Cuanto menor "
            "sea este valor, mayor respaldo existe para considerar "
            "que los ingresos promedio de ambos grupos son diferentes."
        )

        # Interpretación de los resultados
        st.subheader("¿Qué nos dicen los resultados?")

        if np.isfinite(valor_p) and np.isfinite(estadistico_t):

            if valor_p < 0.05:

                st.success(
                    f"""
                    **Se encontraron diferencias entre los dos grupos.**

                    Los resultados muestran que existe suficiente
                    evidencia para considerar que los ingresos
                    mensuales promedio de quienes permanecieron
                    y quienes se retiraron son diferentes.

                    La diferencia observada es de
                    **${diferencia_ingresos:,.2f} mensuales**.

                    Esto significa que ambos grupos presentan
                    distintos niveles de ingreso en los registros
                    analizados.
                    """
                )

            else:

                st.info(
                    """
                    **No encontramos pruebas suficientes de una diferencia.**

                    Aunque los ingresos de ambos grupos pueden ser
                    distintos, los resultados no permiten asegurar
                    que exista una diferencia clara entre sus
                    promedios.

                    Esto no significa que ambos grupos reciban
                    exactamente el mismo ingreso, sino que la
                    información disponible no permite confirmar
                    una diferencia.
                    """
                )

        else:

            st.warning(
                "No fue posible obtener un resultado confiable "
                "con los datos seleccionados. Revisa los filtros "
                "o la información disponible."
            )

        st.caption(
            "Esta comparación permite identificar diferencias entre "
            "los grupos, pero no demuestra que el ingreso mensual "
            "sea la causa de la decisión de abandonar la empresa."
        )

        st.divider()

        # Utilidad para la organización
        st.subheader("¿Cómo puede aprovechar esta información la empresa?")

        if ingreso_activos > ingreso_salidas:

            interpretacion_salarial = (
                "Las personas que se retiraron de la empresa recibían "
                "un ingreso mensual promedio inferior al de quienes "
                "permanecieron."
            )

        elif ingreso_activos < ingreso_salidas:

            interpretacion_salarial = (
                "Las personas que se retiraron de la empresa recibían "
                "un ingreso mensual promedio superior al de quienes "
                "permanecieron."
            )

        else:

            interpretacion_salarial = (
                "Los dos grupos presentan el mismo ingreso mensual "
                "promedio."
            )

        st.markdown(f"""
        {interpretacion_salarial}

        Esta información puede servir como punto de partida para que
        el área de Recursos Humanos revise las condiciones salariales,
        las responsabilidades de cada cargo y las oportunidades de
        crecimiento que ofrece la organización.

        También puede ayudar a identificar aspectos que merecen
        una revisión más detallada para comprender mejor la
        permanencia de los trabajadores.

        **Es importante recordar que recibir un ingreso diferente
        no significa que esa sea la razón por la que una persona
        decide retirarse.**
        """)

    else:

        st.warning(
            "No hay suficientes personas en ambos grupos para realizar "
            "esta comparación. Se necesitan al menos dos personas "
            "que hayan permanecido y dos que se hayan retirado. "
            "Modifica los filtros seleccionados para continuar."
        )

    st.divider()

    st.caption(
        "Nota: Los resultados se calculan utilizando únicamente "
        "los registros que cumplen los filtros seleccionados "
        "en el panel lateral."
    )








with tab_hallazgos:

    st.header("Hallazgos del análisis")

    st.markdown("""
    En esta sección se presentan los principales resultados del análisis
    de rotación laboral. Las cifras, las visualizaciones y las
    interpretaciones se actualizan según los filtros seleccionados.
    """)

    # --------------------------------------------------
    # CÁLCULO DE RESULTADOS SEGÚN LOS FILTROS
    # --------------------------------------------------

    total_filtrado = len(df_filtrado)

    empleados_activos = (
        df_filtrado["Attrition"] == "No"
    ).sum()

    empleados_salieron = (
        df_filtrado["Attrition"] == "Yes"
    ).sum()

    if total_filtrado > 0:
        porcentaje_activos = empleados_activos / total_filtrado * 100
        porcentaje_salidas = empleados_salieron / total_filtrado * 100
    else:
        porcentaje_activos = 0
        porcentaje_salidas = 0

    # --------------------------------------------------
    # 1. ¿QUÉ ANALICÉ?
    # --------------------------------------------------

    st.subheader("1. ¿Qué analicé?")

    st.markdown(f"""
    Se analizó el conjunto de datos **IBM HR Analytics Employee Attrition
    & Performance**, que contiene información sobre los empleados de una
    organización, incluyendo características como edad, departamento,
    ingresos mensuales, nivel del cargo y permanencia en la empresa.

    Para este análisis se consideran **{total_filtrado:,} registros**
    después de aplicar los filtros seleccionados. El propósito es
    identificar características relacionadas con la permanencia o
    salida de los colaboradores.
    """)

    # --------------------------------------------------
    # 2. ¿QUÉ ENCONTRÉ?
    # --------------------------------------------------

    st.subheader("2. ¿Qué encontré?")

    if total_filtrado > 0:

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Empleados analizados",
            f"{total_filtrado:,}"
        )

        col2.metric(
            "Permanecen en la empresa",
            f"{empleados_activos:,}",
            f"{porcentaje_activos:.2f}%"
        )

        col3.metric(
            "Salieron de la empresa",
            f"{empleados_salieron:,}",
            f"{porcentaje_salidas:.2f}%"
        )

        # Gráfico 1: permanencia y salida
        st.markdown("#### Permanencia y salida de empleados")

        fig, ax = plt.subplots(figsize=(8, 4))

        categorias = ["Permanecen", "Salieron"]
        cantidades = [empleados_activos, empleados_salieron]

        barras = ax.bar(
            categorias,
            cantidades,
            color=[PALETA["rosa_medio"], PALETA["fucsia"]]
        )

        ax.set_title("Situación laboral de los empleados")
        ax.set_ylabel("Cantidad de empleados")
        ax.set_xlabel("Situación laboral")

        ax.bar_label(barras, padding=3)

        sns.despine()
        plt.tight_layout()

        st.pyplot(fig)
        plt.close(fig)

        
        # Gráfico 2: permanencia y salida por departamento
        st.markdown(
            "#### Permanencia y salida de empleados por departamento"
        )

        rotacion_departamento = (
            df_filtrado.groupby(["Department", "Attrition"])
            .size()
            .unstack(fill_value=0)
            .reindex(columns=["No", "Yes"], fill_value=0)
        )

        rotacion_departamento = rotacion_departamento.rename(
            columns={
                "No": "Permanecieron",
                "Yes": "Salieron"
            }
        )

        if not rotacion_departamento.empty:

            fig, ax = plt.subplots(figsize=(9, 5))

            rotacion_departamento.plot(
                kind="bar",
                ax=ax,
                color=[
                    PALETA["rosa_medio"],
                    PALETA["fucsia"]
                ],
                width=0.7
            )

            ax.set_title(
                "Situación laboral de los empleados por departamento"
            )
            ax.set_xlabel("Departamento")
            ax.set_ylabel("Cantidad de empleados")
            ax.set_xticklabels(
                rotacion_departamento.index,
                rotation=0
            )

            ax.legend(title="Situación laboral")

            sns.despine()
            plt.tight_layout()

            st.pyplot(fig)
            plt.close(fig)

    
        # Interpretación dinámica de permanencia
        if empleados_salieron > empleados_activos:
            interpretacion_rotacion = (
                "En el grupo filtrado predominan los empleados que salieron "
                "de la organización."
            )
        elif empleados_salieron < empleados_activos:
            interpretacion_rotacion = (
                "En el grupo filtrado predominan los empleados que "
                "permanecen en la organización."
            )
        else:
            interpretacion_rotacion = (
                "En el grupo filtrado existe la misma cantidad de empleados "
                "que permanecen y que salieron."
            )

        # Identificar el departamento con mayor cantidad de salidas
        salidas_departamento = rotacion_departamento["Salieron"]

        if salidas_departamento.sum() > 0:

            departamento_mas_salidas = salidas_departamento.idxmax()
            cantidad_mayor_salidas = salidas_departamento.max()

            interpretacion_departamento = (
                f"El departamento con mayor cantidad de salidas es "
                f"{departamento_mas_salidas}, con "
                f"{cantidad_mayor_salidas} empleados."
            )

        else:
            interpretacion_departamento = (
                "No se registran salidas de empleados en los departamentos "
                "incluidos en los filtros."
            )

        st.markdown("**Interpretación de los resultados:**")

        st.markdown(
            f"- {interpretacion_rotacion}"
        )

        st.markdown(
            f"- {interpretacion_departamento}"
        )





        
   

    else:
        st.warning(
            "No hay registros que coincidan con los filtros seleccionados. "
            "Modifica los filtros para consultar los hallazgos."
        )

  
    # --------------------------------------------------
    # 3. ¿QUÉ SIGNIFICA?
    # --------------------------------------------------

    st.subheader("3. ¿Qué significa?")

    if total_filtrado > 0:

        # Interpretación de permanencia y salida
        st.markdown(f"""
        Los resultados permiten observar cómo se comporta la permanencia
        laboral dentro del grupo de empleados seleccionado. Actualmente,
        el **{porcentaje_activos:.2f}%** permanece en la organización,
        mientras que el **{porcentaje_salidas:.2f}%** corresponde a
        colaboradores que salieron.

        Estas diferencias permiten reconocer posibles patrones relacionados
        con la rotación laboral y los ingresos mensuales. Sin embargo,
        los resultados muestran asociaciones y diferencias entre grupos,
        por lo que no permiten afirmar que una característica sea la causa
        directa de la salida de un empleado.
        """)

        # Análisis dinámico de correlación
        st.markdown(
            "#### Relación entre el nivel del cargo y los ingresos mensuales"
        )

        datos_correlacion = df_filtrado[
            ["JobLevel", "MonthlyIncome"]
        ].dropna()

        if (
            len(datos_correlacion) >= 2
            and datos_correlacion["JobLevel"].nunique() > 1
            and datos_correlacion["MonthlyIncome"].nunique() > 1
        ):

            correlacion = datos_correlacion[
                "JobLevel"
            ].corr(datos_correlacion["MonthlyIncome"])

            intensidad = abs(correlacion)

            if intensidad >= 0.70:
                descripcion_intensidad = "muy marcada"
            elif intensidad >= 0.40:
                descripcion_intensidad = "moderada"
            elif intensidad >= 0.20:
                descripcion_intensidad = "débil"
            else:
                descripcion_intensidad = "muy débil"

            if correlacion > 0:
                descripcion_relacion = (
                    "los empleados que ocupan cargos de mayor nivel "
                    "generalmente reciben ingresos mensuales más altos"
                )
            else:
                descripcion_relacion = (
                    "los empleados que ocupan cargos de mayor nivel "
                    "generalmente presentan ingresos mensuales más bajos"
                )

            st.markdown(f"""
            Los resultados muestran que {descripcion_relacion}.
            Esta relación es **{descripcion_intensidad}**, con un valor
            de **{correlacion:.3f}**, lo que indica cómo se relacionan
            el nivel del cargo y la remuneración dentro del grupo de
            empleados seleccionado.

            Para la empresa, este resultado permite revisar si los salarios
            corresponden con el nivel de responsabilidad de cada puesto
            y analizar cómo se distribuyen los ingresos entre los empleados.
            También puede servir para comparar las condiciones salariales
            de quienes permanecen en la organización con las de quienes
            se retiran, e identificar posibles aspectos que requieran
            atención.

            Es importante aclarar que esta relación no significa que el
            nivel del cargo determine por sí solo los ingresos ni explica
            directamente por qué un empleado decide retirarse. Por ello,
            debe analizarse junto con otros factores laborales antes de
            tomar decisiones.
            """)

        else:
            st.info(
                "No hay suficientes datos o variación en las variables "
                "seleccionadas para analizar la relación entre el nivel "
                "del cargo y los ingresos mensuales."
            )

    else:
        st.markdown(
            "No es posible interpretar los resultados porque no existen "
            "registros disponibles con la combinación actual de filtros."
        )


   

    # --------------------------------------------------
    # 4. ¿QUÉ SE RECOMENDARÍA?
    # --------------------------------------------------

    st.subheader("4. ¿Qué se recomendaría?")

    if total_filtrado > 0:

        if empleados_salieron > 0:
            st.markdown("""
            - Analizar las condiciones laborales de los empleados que
              salieron para identificar posibles factores asociados con
              la rotación.
            """)

        if empleados_activos > 0:
            st.markdown("""
            - Identificar las condiciones que favorecen la permanencia
              de los colaboradores y fortalecer las prácticas que
              contribuyen a su satisfacción.
            """)

        if empleados_salieron > empleados_activos:
            st.markdown("""
            - Priorizar la revisión de las estrategias de retención,
              acompañamiento y desarrollo del talento humano en el grupo
              analizado.
            """)
        else:
            st.markdown("""
            - Mantener el seguimiento de los indicadores de rotación
              y evaluar periódicamente las condiciones laborales.
            """)

        st.markdown("""
        - Complementar el análisis con información sobre satisfacción,
          clima organizacional, oportunidades de crecimiento y motivos
          de salida para comprender mejor el comportamiento de la rotación.
        """)

    else:
        st.markdown(
            "Selecciona filtros que permitan obtener registros para "
            "generar recomendaciones basadas en los resultados."
        )

    st.divider()

    st.caption(
        "Nota: Los hallazgos y las visualizaciones de esta sección "
        "se calculan con los registros resultantes de los filtros "
        "seleccionados en el panel lateral."
    )
