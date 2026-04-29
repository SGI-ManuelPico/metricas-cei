from datetime import date, timedelta

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import api_client

CHART_LAYOUT = dict(
    font=dict(family="Inter, sans-serif", size=12),
    margin=dict(t=30, b=40, l=50, r=30),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    hoverlabel=dict(bgcolor="white", font_size=13),
)

PALETTE = ["#4F8BF9", "#FF6B6B", "#00C9A7", "#845EC2", "#FFC75F", "#F9F871"]


def inject_css():
    st.markdown("""
    <style>
        [data-testid="stMetric"] {
            background: linear-gradient(135deg, #f8f9fc 0%, #eef1f8 100%);
            border: 1px solid #e3e7f1;
            border-radius: 12px;
            padding: 16px 20px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.04);
        }
        [data-testid="stMetric"] label {
            color: #6b7280;
            font-size: 0.85rem;
            font-weight: 500;
            letter-spacing: 0.02em;
        }
        [data-testid="stMetric"] [data-testid="stMetricValue"] {
            font-size: 1.6rem;
            font-weight: 700;
            color: #1f2937;
        }
        .block-container { padding-top: 2rem; }
        section[data-testid="stSidebar"] > div { padding-top: 1.5rem; }
        h1 { font-weight: 700 !important; letter-spacing: -0.02em; }
        h3 { color: #374151 !important; font-weight: 600 !important; }
        .stTabs [data-baseweb="tab-list"] { gap: 4px; }
        .stTabs [data-baseweb="tab"] {
            border-radius: 8px 8px 0 0;
            padding: 8px 16px;
            font-size: 0.85rem;
        }
    </style>
    """, unsafe_allow_html=True)


def format_money(value: float) -> str:
    if abs(value) >= 1_000_000_000:
        return f"${value / 1_000_000_000:,.1f}B"
    if abs(value) >= 1_000_000:
        return f"${value / 1_000_000:,.1f}M"
    if abs(value) >= 1_000:
        return f"${value / 1_000:,.0f}K"
    return f"${value:,.0f}"


def styled_chart(fig: go.Figure, height: int = 400) -> go.Figure:
    fig.update_layout(**CHART_LAYOUT, height=height)
    fig.update_xaxes(showgrid=False, showline=True, linecolor="#e5e7eb")
    fig.update_yaxes(showgrid=True, gridcolor="#f3f4f6", showline=False)
    return fig


def render_sidebar_filters(
    show_estado: bool = False,
    estado_source: str = "solicitud",
    show_rango_precio: bool = False,
    show_tipo_odc: bool = False,
):
    with st.sidebar:
        st.markdown("### Filtros")

        default_start = date.today() - timedelta(days=365)
        col_d1, col_d2 = st.columns(2)
        with col_d1:
            fecha_inicio = st.date_input("Desde", value=default_start, key="f_inicio")
        with col_d2:
            fecha_fin = st.date_input("Hasta", value=date.today(), key="f_fin")

        st.markdown("**Línea de negocio**")
        try:
            lineas_data = api_client.get_lineas_negocio()
        except Exception:
            lineas_data = []
            st.error("No se pudo cargar líneas")
        opciones_linea = {item["nombre"]: item["prefijo"] for item in lineas_data}
        lineas_sel = st.multiselect(
            "Líneas",
            options=list(opciones_linea.keys()),
            default=list(opciones_linea.keys()),
            key="f_lineas",
            label_visibility="collapsed",
        )
        lineas = [opciones_linea[n] for n in lineas_sel] if lineas_sel else None

        st.markdown("**Subcentro de costos**")
        try:
            subcentros_data = api_client.get_subcentros()
        except Exception:
            subcentros_data = []
        opciones_sub = {"Todos": None}
        for s in subcentros_data:
            opciones_sub[f"{s['codigo']} - {s['nombre']}"] = s["codigo"]
        subcentro_sel = st.selectbox(
            "Subcentro",
            options=list(opciones_sub.keys()),
            key="f_subcentro",
            label_visibility="collapsed",
        )
        subcentro = opciones_sub[subcentro_sel]

        estados = None
        if show_estado:
            st.markdown("**Estado**")
            try:
                if estado_source == "solicitud":
                    estados_data = api_client.get_estados_solicitud()
                elif estado_source == "requisicion":
                    estados_data = api_client.get_estados_requisicion()
                elif estado_source == "ordencompra":
                    estados_data = api_client.get_estados_ordencompra()
                else:
                    estados_data = []
            except Exception:
                estados_data = []
            opciones_estado = {item["nombre"]: item["id"] for item in estados_data}
            estados_sel = st.multiselect(
                "Estados",
                options=list(opciones_estado.keys()),
                default=list(opciones_estado.keys()),
                key="f_estados",
                label_visibility="collapsed",
            )
            estados = [opciones_estado[n] for n in estados_sel] if estados_sel else None

        tipo_odc = None
        if show_tipo_odc:
            st.markdown("**Tipo de orden**")
            tipo_odc_sel = st.radio(
                "Tipo",
                options=["Todos", "Producto", "Servicio"],
                horizontal=True,
                key="f_tipo_odc",
                label_visibility="collapsed",
            )
            tipo_odc = {"Todos": None, "Producto": "producto", "Servicio": "servicio"}[tipo_odc_sel]

        rango_min = None
        rango_max = None
        if show_rango_precio:
            st.markdown("**Rango de precio**")
            try:
                rangos_data = api_client.get_rangos_precio()
            except Exception:
                rangos_data = []
            opciones_rango = {"Todos": (None, None)}
            for r in rangos_data:
                opciones_rango[r["label"]] = (r["min"], r["max"])
            rango_sel = st.selectbox(
                "Rango",
                options=list(opciones_rango.keys()),
                key="f_rango",
                label_visibility="collapsed",
            )
            rango_min, rango_max = opciones_rango[rango_sel]

        return {
            "fecha_inicio": str(fecha_inicio),
            "fecha_fin": str(fecha_fin),
            "lineas": lineas,
            "subcentro": subcentro,
            "estados": estados,
            "rango_min": rango_min,
            "rango_max": rango_max,
            "tipo_odc": tipo_odc,
        }


def safe_api_call(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except Exception as e:
        st.error(f"Error al cargar datos: {e}")
        return None


def detail_table(data: list[dict], columns: dict[str, str], money_cols: set[str] | None = None):
    """Render a list of dicts as a styled dataframe."""
    if not data:
        return
    money_cols = money_cols or set()
    rows = []
    for item in data:
        row = {}
        for key, label in columns.items():
            val = item.get(key, "")
            if key in money_cols and isinstance(val, (int, float)):
                val = format_money(val)
            row[label] = val
        rows.append(row)
    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)
