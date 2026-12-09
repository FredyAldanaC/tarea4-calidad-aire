import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

# 1. Configuración general de la página
st.set_page_config(
    page_title="Calidad del Aire en Colombia - Dashboard IDEAM",
    page_icon="🌿",
    layout="wide"
)

# 2. Carga y preparación de datos con caché
@st.cache_data
def cargar_datos():
    df = pd.read_csv("calidad_aire_colombia.csv")
    
    diccionario_columnas = {
        'id_estacion': 'ID Estación',
        'latitud': 'Latitud',
        'longitud': 'Longitud',
        'tiempo_de_exposici_n_horas': 'Tiempo Exposición (Horas)',
        'a_o': 'Año',
        'promedio': 'Concentración Promedio',
        'mediana': 'Mediana',
        'percentil_98': 'Percentil 98',
        'm_ximo': 'Concentración Máxima',
        'm_nimo': 'Concentración Mínima',
        'd_as_de_excedencias': 'Días de Excedencias',
        'autoridad_ambiental': 'Autoridad Ambiental',
        'estaci_n': 'Estación de Monitoreo',
        'variable': 'Contaminante (Variable)',
        'unidades': 'Unidades de Medida',
        'nombre_del_departamento': 'Departamento',
        'nombre_del_municipio': 'Municipio',
        'tipo_de_estaci_n': 'Tipo de Estación'
    }
    df = df.rename(columns=diccionario_columnas)
    
    cols_clave = ['Departamento', 'Municipio', 'Contaminante (Variable)', 'Tipo de Estación', 'Concentración Promedio', 'Año']
    df = df.dropna(subset=cols_clave).copy()
    df['Año'] = pd.to_numeric(df['Año'], errors='coerce')
    df['Concentración Promedio'] = pd.to_numeric(df['Concentración Promedio'], errors='coerce')
    df = df.dropna(subset=['Año', 'Concentración Promedio'])
    df['Año'] = df['Año'].astype(int)
    
    # Unificar nombres de departamentos con tildes estándar
    reemplazos_depto = {
        'ATLANTICO': 'ATLÁNTICO',
        'BOGOTA, D.C.': 'BOGOTÁ, D.C.',
        'BOLIVAR': 'BOLÍVAR',
        'BOYACA': 'BOYACÁ',
        'CAQUETA': 'CAQUETÁ',
        'CHOCO': 'CHOCÓ',
        'CORDOBA': 'CÓRDOBA',
        'GUAINIA': 'GUAINÍA',
        'NARINO': 'NARIÑO',
        'QUINDIO': 'QUINDÍO',
        'SAN ANDRES Y PROVIDENCIA': 'ARCHIPIÉLAGO DE SAN ANDRÉS, PROVIDENCIA Y SANTA CATALINA',
        'VAUPES': 'VAUPÉS'
    }
    df['Departamento'] = (
        df['Departamento']
        .astype(str)
        .str.strip()
        .str.upper()
        .replace(reemplazos_depto)
    )
    
    import unicodedata

    def normalizar_municipio(texto):
        texto = str(texto).strip().upper()
        # Proteger la Ñ antes de quitar tildes
        texto = texto.replace('Ñ', '__ENIE__')
        texto = ''.join(
            c for c in unicodedata.normalize('NFD', texto)
            if unicodedata.category(c) != 'Mn'
        )
        texto = texto.replace('__ENIE__', 'Ñ')
        if texto in ['BOGOTA, D.C.', 'BOGOTA D.C.', 'BOGOTA']:
            return 'BOGOTÁ, D.C.'
        return texto

    df['Municipio'] = df['Municipio'].apply(normalizar_municipio)
    
    return df

df = cargar_datos()

# Encabezado principal
st.title("🌿 Monitoreo de la Calidad del Aire en Colombia (IDEAM)")
st.markdown(
    "Tablero interactivo para explorar el comportamiento histórico de los contaminantes atmosféricos "
    "en Colombia, basado en los registros oficiales de las estaciones de monitoreo ambiental del IDEAM."
)

# 3. Barra lateral (Sidebar) con filtros interactivos
st.sidebar.header("Filtros de Exploración")

# Filtro categórico 1: Contaminante
contaminantes_disp = sorted(df['Contaminante (Variable)'].unique())
contaminante_sel = st.sidebar.selectbox(
    "Contaminante atmosférico:",
    options=contaminantes_disp,
    index=contaminantes_disp.index('PM10') if 'PM10' in contaminantes_disp else 0
)

# Filtro categórico 2: Comparativa de Departamentos (vacío = Todos, 1 = Municipios, varios = Comparativa)
departamentos_disp = sorted(df['Departamento'].unique())
departamentos_sel = st.sidebar.multiselect(
    "Departamento(s) a comparar:",
    options=departamentos_disp,
    default=[],
    placeholder="Todos (o elija 1 o varios)"
)

# Filtro numérico: Rango de Años
anio_min = int(df['Año'].min())
anio_max = int(df['Año'].max())
rango_anios = st.sidebar.slider(
    "Período de monitoreo (Año):",
    min_value=anio_min,
    max_value=anio_max,
    value=(anio_min, anio_max)
)

# Construcción del DataFrame filtrado (dff)
filtro = (
    (df['Contaminante (Variable)'] == contaminante_sel) &
    (df['Año'] >= rango_anios[0]) &
    (df['Año'] <= rango_anios[1])
)
if departamentos_sel:
    filtro &= (df['Departamento'].isin(departamentos_sel))

dff = df[filtro].copy()

if dff.empty:
    st.warning("⚠️ No existen registros de este contaminante para la selección realizada. Amplíe el rango de años o cambie de departamento.")
    st.stop()

unidad = dff['Unidades de Medida'].iloc[0] if 'Unidades de Medida' in dff.columns else "µg/m³"
modo_municipios = (1 <= len(departamentos_sel) <= 3)

# ==============================================================================
# SECCIÓN 1: EXPLORACIÓN DE DATOS Y MÉTRICAS
# ==============================================================================
st.header("1. Exploración de Datos")

col1, col2, col3 = st.columns(3)
media_val = dff['Concentración Promedio'].mean()
std_val = dff['Concentración Promedio'].std()
conteo_val = len(dff)

col1.metric("Concentración Promedio", f"{media_val:.2f} {unidad}")
col2.metric("Desviación Estándar", f"{std_val:.2f} {unidad}" if not np.isnan(std_val) else "0.00")
col3.metric("Registros Analizados", f"{conteo_val:,}")

cols_tabla = ['Año', 'Departamento', 'Municipio', 'Tipo de Estación', 'Contaminante (Variable)', 'Concentración Promedio', 'Mediana']
cols_tabla_validas = [c for c in cols_tabla if c in dff.columns]
st.dataframe(dff[cols_tabla_validas], use_container_width=True, height=250)

# ==============================================================================
# SECCIÓN 2: VISUALIZACIONES (DISEÑO LIMPIO Y COLOR CON PROPÓSITO)
# ==============================================================================
st.header("2. Visualizaciones del Comportamiento Ambiental")

# Estilo limpio sin cuadrículas de fondo
sns.set_theme(style="white")

titulo_tab3 = (
    f"Ranking de Municipios ({', '.join(departamentos_sel)})"
    if modo_municipios else
    "Ranking de Departamentos"
)

tab1, tab2, tab3 = st.tabs([
    "Evolución Temporal Anual",
    "Promedio por Tipo de Estación",
    titulo_tab3
])

with tab1:
    tendencia = dff.groupby('Año')['Concentración Promedio'].mean().reset_index()
    
    fig1, ax1 = plt.subplots(figsize=(10, 4.3))
    sns.lineplot(
        data=tendencia,
        x='Año',
        y='Concentración Promedio',
        marker='o',
        color='#1b7837',
        linewidth=2.5,
        markersize=8,
        ax=ax1
    )
    for _, row in tendencia.iterrows():
        ax1.annotate(
            f"{row['Concentración Promedio']:.1f}",
            (row['Año'], row['Concentración Promedio']),
            textcoords="offset points",
            xytext=(0, 10),
            ha='center',
            fontsize=9.5,
            fontweight='bold',
            color='#222222'
        )
    
    y_max1 = tendencia['Concentración Promedio'].max()
    y_min1 = tendencia['Concentración Promedio'].min()
    margen1 = (y_max1 - y_min1) * 0.25 if y_max1 != y_min1 else y_max1 * 0.2 + 1
    ax1.set_ylim(max(0, y_min1 - margen1 * 0.5), y_max1 + margen1)
    
    ax1.set_title(f"Tendencia Histórica Anual de {contaminante_sel} ({rango_anios[0]} - {rango_anios[1]})", fontsize=13, fontweight='bold', pad=22)
    ax1.set_xlabel("Año de Monitoreo", fontsize=11, labelpad=10)
    ax1.set_ylabel(f"Concentración ({unidad})", fontsize=11, labelpad=10)
    ax1.set_xticks(tendencia['Año'].unique())
    sns.despine(ax=ax1)
    plt.tight_layout()
    st.pyplot(fig1)
    
    anios_disp = ", ".join(map(str, sorted(tendencia['Año'].unique())))
    st.caption(f"Años con monitoreo activo para esta selección: {anios_disp}. Algunas estaciones regionales operan por campañas específicas y no reportan en todos los años calendario.")

with tab2:
    resumen_est = dff.groupby('Tipo de Estación')['Concentración Promedio'].mean().sort_values(ascending=False).reset_index()
    
    # Color con propósito: barra más alta resaltada, las demás en gris neutro
    colores_est = ['#D95F02' if i == 0 else '#B8B8B8' for i in range(len(resumen_est))]
    
    fig2, ax2 = plt.subplots(figsize=(9, 4.3))
    sns.barplot(
        data=resumen_est,
        x='Tipo de Estación',
        y='Concentración Promedio',
        hue='Tipo de Estación',
        palette=colores_est,
        legend=False,
        width=0.42,
        ax=ax2
    )
    for container in ax2.containers:
        ax2.bar_label(container, fmt=f'%.2f {unidad}', padding=6, fontsize=10, fontweight='bold')
        
    ax2.set_ylim(0, resumen_est['Concentración Promedio'].max() * 1.22)
    ax2.set_title(f"Nivel Promedio de {contaminante_sel} por Tipo de Estación", fontsize=13, fontweight='bold', pad=22)
    ax2.set_xlabel("Tipo de Estación de Monitoreo", fontsize=11, labelpad=10)
    ax2.set_ylabel(f"Promedio ({unidad})", fontsize=11, labelpad=10)
    sns.despine(ax=ax2)
    plt.tight_layout()
    st.pyplot(fig2)
    st.caption("Se resalta en color naranja la categoría de estación que presenta la mayor concentración promedio registrada.")

with tab3:
    # Si se eligió 1 solo departamento, agrupa por Municipio; de lo contrario, por Departamento
    nivel_geo = 'Municipio' if modo_municipios else 'Departamento'
    titulo_geo = (
        f"Municipios de {departamentos_sel[0]} con Mayor Concentración de {contaminante_sel}"
        if modo_municipios else
        f"Top Departamentos con Mayor Concentración Promedio de {contaminante_sel}"
    )
    
    ranking_geo = (
        dff.groupby(nivel_geo)['Concentración Promedio']
        .mean()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )
    
    # Color con propósito: la barra más alta resaltada en naranja, las demás en gris neutro
    colores_geo = ['#D95F02' if i == 0 else '#B8B8B8' for i in range(len(ranking_geo))]
    
    fig3, ax3 = plt.subplots(figsize=(10, 4.6))
    sns.barplot(
        data=ranking_geo,
        x='Concentración Promedio',
        y=nivel_geo,
        hue=nivel_geo,
        palette=colores_geo,
        legend=False,
        width=0.62,
        ax=ax3
    )
    for container in ax3.containers:
        ax3.bar_label(container, fmt='%.1f', padding=6, fontsize=9.5, fontweight='bold')
        
    ax3.set_xlim(0, ranking_geo['Concentración Promedio'].max() * 1.18)
    ax3.set_title(titulo_geo, fontsize=13, fontweight='bold', pad=22)
    ax3.set_xlabel(f"Concentración Promedio ({unidad})", fontsize=11, labelpad=10)
    ax3.set_ylabel(nivel_geo, fontsize=11, labelpad=10)
    sns.despine(ax=ax3)
    plt.tight_layout()
    st.pyplot(fig3)
    st.caption(f"Ordena de mayor a menor por {nivel_geo.lower()} y destaca en color el territorio con el promedio más elevado.")

# ==============================================================================
# SECCIÓN 3: VALIDACIÓN ESTADÍSTICA
# ==============================================================================
st.header("3. Validación Estadística")

st.markdown(
    "Para comprobar si las diferencias en los niveles registrados entre los distintos **tipos de estación** "
    "(por ejemplo, estaciones fijas frente a indicativas) reflejan un comportamiento real del entorno y no simples "
    "variaciones al azar, se aplicó la prueba estadística no paramétrica de Kruskal-Wallis."
)

grupos = [
    grupo['Concentración Promedio'].values
    for _, grupo in dff.groupby('Tipo de Estación')
    if len(grupo) >= 2
]

if len(grupos) >= 2:
    h_stat, p_val = stats.kruskal(*grupos)
    
    if p_val < 0.05:
        st.success(
            f"**Interpretación de resultados:** Las diferencias observadas en los niveles de **{contaminante_sel}** "
            "entre los distintos tipos de estación son **estadísticamente consistentes y no se deben al azar**. "
            "La ubicación y el tipo de monitoreo influyen de manera efectiva en los valores registrados."
        )
    else:
        st.info(
            f"**Interpretación de resultados:** Con los filtros seleccionados, las diferencias de **{contaminante_sel}** "
            "entre los tipos de estación **no son lo suficientemente marcadas para descartar que se deban al azar**. "
            "El comportamiento resulta similar entre ellas."
        )
        
    with st.expander("Ver detalle técnico de la prueba estadística"):
        st.write(f"**Prueba aplicada:** Kruskal-Wallis (comparación entre {len(grupos)} tipos de estación)")
        st.write(f"**Estadístico H:** {h_stat:.4f}")
        st.write(f"**Valor p (p-value):** {p_val:.4e}")
        st.write("**Nivel de significancia (α):** 0.05")
else:
    st.info("Amplíe la selección de departamentos o el rango de años para contar con al menos dos tipos de estación y ejecutar la comparación estadística.")

# ==============================================================================
# SECCIÓN 4: HALLAZGOS PARA TOMADORES DE DECISIONES (COMPONENTE 2)
# ==============================================================================
st.header("4. Hallazgos Principales")

col_izq, col_der = st.columns([1.25, 1])

with col_izq:
    st.markdown(f"""
    **¿Qué analicé?**  
    Revisé los registros históricos de calidad del aire reportados por las estaciones de monitoreo ambiental del IDEAM en distintos departamentos y municipios de Colombia, evaluando el comportamiento de contaminantes clave como **{contaminante_sel}**.

    **¿Qué encontré?**  
    Aunque la mayoría de las mediciones diarias se mantienen en rangos moderados, existen zonas puntuales con picos muy elevados que disparan los promedios. Además, la mayor parte de las estaciones se concentra en la región Andina y grandes centros urbanos, mientras varios departamentos periféricos cuentan con mediciones intermitentes o por campañas cortas.

    **¿Qué significa?**  
    Los problemas críticos de contaminación del aire en el país no son homogéneos: responden a focos locales de tráfico pesado, actividad industrial o quemas en horarios y corredores específicos, y existe un vacío de información continua en territorios apartados.

    **¿Qué se recomendaría?**  
    Focalizar los planes de alerta temprana y control de emisiones en los municipios con promedios más altos, y ampliar la red de estaciones permanentes en departamentos con baja cobertura para detectar riesgos ambientales a tiempo.
    """)

with col_der:
    resumen_tipos = dff.groupby('Tipo de Estación')['Concentración Promedio'].mean().sort_values(ascending=False).reset_index()
    colores_h = ['#D95F02' if i == 0 else '#B8B8B8' for i in range(len(resumen_tipos))]
    
    fig4, ax4 = plt.subplots(figsize=(6, 4.2))
    sns.barplot(
        data=resumen_tipos,
        x='Tipo de Estación',
        y='Concentración Promedio',
        hue='Tipo de Estación',
        palette=colores_h,
        legend=False,
        width=0.42,
        ax=ax4
    )
    for container in ax4.containers:
        ax4.bar_label(container, fmt='%.2f', padding=5, fontsize=9.5, fontweight='bold')
    ax4.set_ylim(0, resumen_tipos['Concentración Promedio'].max() * 1.22)
    ax4.set_title(f"Promedio General por Tipo de Estación ({contaminante_sel})", fontsize=11, fontweight='bold', pad=18)
    ax4.set_xlabel("Tipo de Estación", fontsize=10, labelpad=8)
    ax4.set_ylabel(f"Promedio ({unidad})", fontsize=10, labelpad=8)
    sns.despine(ax=ax4)
    plt.tight_layout()
    st.pyplot(fig4)