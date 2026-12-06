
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

df = cargar_datos()
# Limpiar nombres de columnas
df.columns = df.columns.str.strip()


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
# PESTAÑA 3: VALIDACIÓN ESTADÍSTICA
# --------------------------------------------------

with tab_validacion:

    st.header("Comparación de los ingresos mensuales")

    st.markdown("""
    En esta sección queremos responder una pregunta:
    **¿Las personas que abandonaron la empresa recibían
    salarios diferentes a quienes decidieron quedarse?**

    Para responderla, comparamos los ingresos de los dos grupos
    y comprobamos si la diferencia encontrada es suficientemente
    importante como para no considerarla una simple coincidencia.
    """)

    # Separar los ingresos según el estado de rotación
    ingresos_no = df.loc[
        df["Attrition"] == "No", "MonthlyIncome"
    ].dropna()

    ingresos_si = df.loc[
        df["Attrition"] == "Yes", "MonthlyIncome"
    ].dropna()

    # Realizar la comparación de los dos grupos
    resultado_t = stats.ttest_ind(
        ingresos_no,
        ingresos_si,
        equal_var=False
    )

    estadistico_t = resultado_t.statistic
    valor_p = resultado_t.pvalue

    # Calcular los valores necesarios
    ingreso_activos = ingresos_no.mean()
    ingreso_salidas = ingresos_si.mean()
    diferencia_ingresos = ingreso_activos - ingreso_salidas

    # Mostrar los ingresos de cada grupo
    st.subheader("¿Cuánto recibían los empleados?")

    col1, col2 = st.columns(2)

    col1.metric(
        "Quienes permanecieron",
        f"${ingreso_activos:,.2f}"
    )

    col2.metric(
        "Quienes se retiraron",
        f"${ingreso_salidas:,.2f}"
    )

    st.info(
        f"""
        **Diferencia entre los dos grupos: ${diferencia_ingresos:,.2f}**

        En otras palabras, quienes permanecieron en la empresa
        recibían aproximadamente ${diferencia_ingresos:,.2f}
        más al mes que quienes se retiraron.
        """
    )

    st.divider()

    # Resultados de la comparación
    st.subheader("¿La diferencia encontrada es importante?")

    st.markdown("""
    No basta con observar que dos cantidades son diferentes.
    También necesitamos comprobar si esa diferencia es lo
    suficientemente clara como para considerar que existe
    una verdadera diferencia entre los grupos estudiados.
    """)

    col1, col2 = st.columns(2)

    col1.metric(
        "Resultado de la comparación",
        f"{estadistico_t:.4f}"
    )

    col2.metric(
        "Valor obtenido en la comprobación",
        f"{valor_p:.4e}"
    )

    st.caption(
        "El segundo valor permite comprobar si la diferencia "
        "encontrada es suficientemente clara. Cuanto más pequeño "
        "es, mayor es la evidencia de que los grupos presentan "
        "ingresos diferentes."
    )
    st.caption(
    "La prueba estadística se realiza sobre el conjunto completo "
    "de datos para conservar la comparabilidad con el análisis anterior."
)

    # Interpretación de los resultados
    st.subheader("¿Qué nos dicen estos resultados?")

    if valor_p < 0.05:

        st.success(
            """
            **La diferencia encontrada cuenta con suficiente respaldo.**

            Los resultados muestran que los ingresos mensuales
            de quienes permanecieron en la empresa son diferentes
            a los de quienes se retiraron.

            La diferencia observada es demasiado marcada para
            considerarla una simple coincidencia dentro de los
            datos analizados. Por lo tanto, podemos afirmar que
            ambos grupos presentan comportamientos salariales
            diferentes.
            """
        )

    else:

        st.info(
            """
            **No encontramos suficiente evidencia de una diferencia.**

            Aunque los salarios de ambos grupos pueden presentar
            algunas variaciones, los resultados no permiten afirmar
            con suficiente seguridad que exista una diferencia
            importante entre ellos.

            Por esta razón, sería necesario revisar otros aspectos
            de los empleados para comprender mejor su comportamiento.
            """
        )

    st.divider()

    # Utilidad para la organización
    st.subheader("¿Por qué es importante este resultado?")

    st.markdown(
        """
        Este resultado permite identificar que las condiciones
        salariales merecen atención al estudiar por qué algunos
        trabajadores deciden abandonar una organización.

        Para la empresa, esta información puede ser un punto
        de partida para revisar si los salarios son adecuados
        según las responsabilidades de cada cargo, si existen
        diferencias entre puestos similares y si los empleados
        cuentan con oportunidades de crecimiento.

        **Es importante tener presente que estos resultados
        no demuestran que un salario menor sea la razón por
        la que una persona se retira.** Lo que muestran es
        que, en los datos analizados, quienes abandonaron
        la organización recibían menos dinero que quienes
        permanecieron en ella.
        """
    )

    st.caption(
        "La comparación utiliza un valor de referencia de 0.05. "
        "Los resultados muestran diferencias entre los grupos, "
        "pero no permiten establecer por sí solos las razones "
        "por las que los empleados abandonaron la organización."
    )


# --------------------------------------------------
# PESTAÑA 4: HALLAZGOS Y NARRATIVA ANALÍTICA
# --------------------------------------------------

with tab_hallazgos:

    st.header("Hallazgos y conclusiones del análisis")

    # Cifras generales del dataset
    total = len(df)
    salidas = (df["Attrition"] == "Yes").sum()
    activos = (df["Attrition"] == "No").sum()
    porcentaje_salidas = (salidas / total) * 100

    # Ingresos por grupo
    ingreso_activos = df.loc[
        df["Attrition"] == "No", "MonthlyIncome"
    ].mean()

    ingreso_salidas = df.loc[
        df["Attrition"] == "Yes", "MonthlyIncome"
    ].mean()

    diferencia_ingresos = ingreso_activos - ingreso_salidas

    # Antigüedad por grupo
    antiguedad_activos = df.loc[
        df["Attrition"] == "No", "YearsAtCompany"
    ].mean()

    antiguedad_salidas = df.loc[
        df["Attrition"] == "Yes", "YearsAtCompany"
    ].mean()

    diferencia_antiguedad = antiguedad_activos - antiguedad_salidas

    # --------------------------------------------------
    # 1. ¿QUÉ ANALICÉ?
    # --------------------------------------------------

    st.subheader("1. ¿Qué analicé?")

    st.markdown(
        f"""
        Se analizó un conjunto de datos de recursos humanos
        correspondiente al **IBM HR Analytics Employee Attrition
        & Performance**, que contiene información de
        **{total:,} empleados**.

        Los registros incluyen características como la edad,
        el departamento, el nivel del cargo, los ingresos
        mensuales, la antigüedad en la empresa y el estado
        laboral de cada trabajador.

        El propósito fue comprender cómo se comporta la salida
        de empleados e identificar diferencias entre quienes
        permanecieron en la organización y quienes decidieron
        retirarse.
        """
    )

    st.divider()

    # --------------------------------------------------
    # 2. ¿QUÉ ENCONTRÉ?
    # --------------------------------------------------

    st.subheader("2. ¿Qué encontré?")

    st.markdown(
        f"""
        Se identificó que **{salidas:,} empleados** abandonaron
        la organización, lo que representa el **{porcentaje_salidas:.2f}%**
        del total analizado.

        También se encontraron diferencias en los ingresos:
        quienes permanecieron recibían en promedio
        **${ingreso_activos:,.2f} mensuales**, mientras que
        quienes se retiraron recibían **${ingreso_salidas:,.2f}**.

        Por otra parte, los empleados que continuaron en la empresa
        tenían una antigüedad promedio de **{antiguedad_activos:.2f} años**,
        frente a **{antiguedad_salidas:.2f} años** de quienes
        abandonaron la organización.
        """
    )

    # Primera visualización: cantidad de empleados
    st.markdown("**Distribución de empleados según su permanencia**")

    conteo_rotacion = pd.Series({
        "Permanecieron": activos,
        "Se retiraron": salidas
    })

    fig, ax = plt.subplots(figsize=(7, 3))

    conteo_rotacion.plot(
        kind="bar",
        color=[PALETA["rosa_claro"], PALETA["fucsia"]],
        ax=ax
    )

    ax.set_title("¿Cuántos empleados permanecieron y cuántos se retiraron?")
    ax.set_xlabel("Situación de los empleados")
    ax.set_ylabel("Cantidad de empleados")
    ax.tick_params(axis="x", rotation=0)

    plt.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

    # Segunda visualización: ingresos promedio
    st.markdown("**Comparación de los ingresos mensuales promedio**")

    ingresos_comparacion = pd.Series({
        "Permanecieron": ingreso_activos,
        "Se retiraron": ingreso_salidas
    })

    fig, ax = plt.subplots(figsize=(7, 3))

    ingresos_comparacion.plot(
        kind="bar",
        color=[PALETA["rosa_claro"], PALETA["fucsia"]],
        ax=ax
    )

    ax.set_title("Ingreso mensual promedio según la permanencia")
    ax.set_xlabel("Situación de los empleados")
    ax.set_ylabel("Ingreso mensual")
    ax.tick_params(axis="x", rotation=0)

    plt.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

    st.divider()

    # --------------------------------------------------
    # 3. ¿QUÉ SIGNIFICA?
    # --------------------------------------------------

    st.subheader("3. ¿Qué significa?")

    st.markdown(
        f"""
        Los resultados muestran que existen diferencias entre
        las personas que permanecieron en la empresa y aquellas
        que se retiraron.

        En particular, quienes abandonaron la organización
        recibían aproximadamente **${diferencia_ingresos:,.2f}
        menos al mes** y habían trabajado allí alrededor de
        **{diferencia_antiguedad:.2f} años menos** que quienes
        continuaron vinculados.

        Esto significa que las condiciones salariales y la
        experiencia de los trabajadores dentro de la organización
        son aspectos importantes que merecen ser revisados
        al estudiar la rotación laboral.

        Sin embargo, estas diferencias no demuestran por sí solas
        las razones por las que una persona decide retirarse.
        """
    )

    st.divider()

    # --------------------------------------------------
    # 4. ¿QUÉ SE RECOMENDARÍA?
    # --------------------------------------------------

    st.subheader("4. ¿Qué se recomendaría?")

    st.markdown(
        """
        A partir de los resultados, se recomienda que la
        organización revise las condiciones salariales y las
        oportunidades de crecimiento profesional, especialmente
        para los trabajadores que llevan menos tiempo vinculados.

        También sería conveniente realizar un seguimiento a la
        experiencia de los empleados durante sus primeros años,
        identificar posibles dificultades en sus áreas de trabajo
        y fortalecer las estrategias de acompañamiento y desarrollo
        profesional.

        Finalmente, se recomienda complementar este análisis con
        información sobre satisfacción laboral, clima organizacional
        y motivos de retiro. De esta manera, la empresa podría
        comprender mejor los factores asociados a la rotación
        y tomar decisiones respaldadas por más información.
        """
    )

    st.divider()

    st.subheader("Conclusión general")

    st.markdown(
        """
        El análisis permitió reconocer diferencias en los ingresos
        y en el tiempo de permanencia entre los empleados que
        continuaron trabajando en la organización y aquellos
        que se retiraron.

        Estos hallazgos ofrecen información útil para orientar
        futuras revisiones de las condiciones laborales y las
        estrategias de permanencia del personal. No obstante,
        deben interpretarse como patrones observados en los datos,
        y no como una demostración de las causas de la rotación.
        """
    )

    st.caption(
        "Los resultados de esta sección corresponden al conjunto "
        "completo de datos, sin aplicar los filtros de la barra lateral."
    )
