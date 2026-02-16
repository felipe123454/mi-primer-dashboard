import streamlit as st
import pandas as pd
import plotly.express as px

# 1. CONFIGURACIÓN DE LA PÁGINA
st.set_page_config(page_title="Dashboard Pro de Ventas", layout="wide", page_icon="📊")

# Estilo CSS simple para mejorar la apariencia de las métricas
st.markdown("""
    <style>
    [data-testid="stMetricValue"] { font-size: 28px; color: #0083B8; }
    div.stButton > button:first-child { background-color: #0083B8; color: white; }
    </style>
    """, unsafe_allow_html=True)

# 2. CARGA DE DATOS (ETL)
@st.cache_data
def load_data():
    # Cargamos el archivo que ya verificamos en la carpeta data
    df = pd.read_csv("data/ventas.csv", encoding='latin1')
    # Convertir fecha y limpiar nombres si fuera necesario
    df['Order Date'] = pd.to_datetime(df['Order Date'])
    return df

try:
    df = load_data()

    # 3. BARRA LATERAL - FILTROS
    st.sidebar.image("https://cdn-icons-png.flaticon.com/512/3222/3222672.png", width=100)
    st.sidebar.title("Panel de Control")
    st.sidebar.markdown("Usa los filtros para segmentar el análisis")
    
    region_filter = st.sidebar.multiselect(
        "Selecciona la Región:",
        options=df["Region"].unique(),
        default=df["Region"].unique()
    )

    # Filtrado dinámico
    df_selection = df.query("Region == @region_filter")

    # 4. TÍTULO Y MÉTRICAS PRINCIPALES (KPIs)
    st.title("📊 Dashboard de Performance de Ventas")
    st.markdown("##")

    total_sales = int(df_selection["Sales"].sum())
    total_profit = int(df_selection["Profit"].sum())
    total_orders = df_selection["Order ID"].nunique()

    # Layout de 3 columnas para KPIs
    kpi1, kpi2, kpi3 = st.columns(3)
    kpi1.metric("Ventas Totales", f"US$ {total_sales:,}", help="Suma bruta de todas las ventas")
    kpi2.metric("Ganancia Neta", f"US$ {total_profit:,}", help="Ganancia después de costos")
    kpi3.metric("Total Pedidos", f"{total_orders:,}", help="Número de órdenes únicas")

    st.markdown("---")

    # 5. ANÁLISIS VISUAL (GRÁFICAS)
    
    # Fila 1: Temporal y Categorías
    col_left, col_right = st.columns(2)

    with col_left:
        st.subheader("📈 Evolución de Ventas")
        # Agrupamos por mes para que sea legible
        sales_by_date = df_selection.resample('M', on='Order Date').sum(numeric_only=True)
        fig_time = px.line(sales_by_date, x=sales_by_date.index, y="Sales", 
                          template="plotly_white", line_shape="spline")
        st.plotly_chart(fig_time, use_container_width=True)

    with col_right:
        st.subheader("📦 Ventas por Categoría")
        sales_by_category = df_selection.groupby("Category").sum(numeric_only=True).sort_values(by="Sales")
        fig_cat = px.bar(sales_by_category, x="Sales", y=sales_by_category.index, 
                        orientation="h", color_discrete_sequence=["#0083B8"])
        st.plotly_chart(fig_cat, use_container_width=True)

    # Fila 2: Mapa y Correlación
    st.markdown("---")
    col_map, col_scatter = st.columns([2, 1]) # El mapa ocupa el doble que el scatter

    with col_map:
        st.subheader("📍 Distribución Geográfica")
        sales_by_state = df_selection.groupby("State").sum(numeric_only=True).reset_index()
        fig_map = px.choropleth(sales_by_state, locations="State", locationmode="USA-states",
                               color="Sales", scope="usa", color_continuous_scale="Viridis")
        st.plotly_chart(fig_map, use_container_width=True)

    with col_scatter:
        st.subheader("🔍 Ventas vs Profit")
        fig_scatter = px.scatter(df_selection, x="Sales", y="Profit", color="Category",
                                hover_name="Sub-Category", template="plotly_white")
        st.plotly_chart(fig_scatter, use_container_width=True)

    # 6. TABLA DE DATOS (Opcional al final)
    with st.expander("👀 Ver tabla de datos crudos"):
        st.dataframe(df_selection)

except Exception as e:
    st.error(f"Error crítico: {e}")
    st.info("Asegúrate de que 'data/ventas.csv' exista y tenga las columnas correctas.")