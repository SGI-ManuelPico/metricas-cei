import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import api_client
from components import (
    PALETTE,
    detail_table,
    format_money,
    inject_css,
    render_sidebar_filters,
    safe_api_call,
    styled_chart,
)

st.set_page_config(page_title="Anticipos - CEI", page_icon="💵", layout="wide")
inject_css()

st.title("💵 Anticipos")
st.caption("Análisis de anticipos por destino, línea de negocio y rango de monto")

filtros = render_sidebar_filters()
params = {
    "fecha_inicio": filtros["fecha_inicio"],
    "fecha_fin": filtros["fecha_fin"],
    "lineas": filtros["lineas"],
    "subcentro": filtros["subcentro"],
}

# ── Conteo y monto mensual ────────────────────────────────────────────
st.subheader("Evolución Mensual")
with st.spinner("Cargando..."):
    mensual = safe_api_call(api_client.get_ant_mensual, **params)

if mensual:
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=[d["mes"] for d in mensual],
        y=[d["cantidad"] for d in mensual],
        name="Cantidad",
        marker_color=PALETTE[3],
        opacity=0.7,
        text=[str(d["cantidad"]) for d in mensual],
        textposition="outside", textfont_size=10,
    ))
    fig.add_trace(go.Scatter(
        x=[d["mes"] for d in mensual],
        y=[d["monto"] for d in mensual],
        name="Monto ($)",
        mode="lines+markers",
        line=dict(color=PALETTE[1], width=3),
        marker=dict(size=7),
        yaxis="y2",
        hovertemplate="%{text}<extra>Monto</extra>",
        text=[format_money(d["monto"]) for d in mensual],
    ))
    fig.update_layout(
        yaxis=dict(title="Cantidad", side="left"),
        yaxis2=dict(title="Monto ($)", side="right", overlaying="y", showgrid=False),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        xaxis_title="", bargap=0.3,
    )
    st.plotly_chart(styled_chart(fig, 400), use_container_width=True)
elif mensual is not None:
    st.info("Sin datos para el período seleccionado")

st.divider()

# ── Por estado + Top destinos ─────────────────────────────────────────
col_e, col_d = st.columns(2)

with col_e:
    st.subheader("Por Estado")
    with st.spinner(""):
        por_estado = safe_api_call(api_client.get_ant_por_estado, **params)
    if por_estado:
        fig = px.pie(por_estado, values="cantidad", names="estado", color_discrete_sequence=PALETTE, hole=0.45)
        fig.update_traces(textposition="outside", textinfo="label+percent+value", textfont_size=11)
        st.plotly_chart(styled_chart(fig, 380), use_container_width=True)

        with st.expander("Ver montos por estado"):
            detail_table(
                por_estado,
                {"estado": "Estado", "cantidad": "Cantidad", "monto": "Monto"},
                money_cols={"monto"},
            )
    elif por_estado is not None:
        st.info("Sin datos")

with col_d:
    st.subheader("Top 10 Destinos")
    with st.spinner(""):
        top_dest = safe_api_call(api_client.get_ant_top_destinos, **params)
    if top_dest:
        fig = go.Figure(go.Bar(
            y=[d["destino"] for d in top_dest],
            x=[d["cantidad"] for d in top_dest],
            orientation="h",
            text=[f"{d['cantidad']}  ({format_money(d['monto'])})" for d in top_dest],
            textposition="outside",
            marker=dict(
                color=[d["cantidad"] for d in top_dest],
                colorscale=[[0, "#d0bfff"], [1, "#7048e8"]],
            ),
        ))
        fig.update_layout(yaxis=dict(autorange="reversed"), xaxis_title="", yaxis_title="")
        st.plotly_chart(styled_chart(fig, 420), use_container_width=True)
    elif top_dest is not None:
        st.info("Sin datos")

st.divider()

# ── Por línea + Distribución de montos ────────────────────────────────
col_l, col_m = st.columns(2)

with col_l:
    st.subheader("Por Línea de Negocio")
    ln_params = {
        "fecha_inicio": filtros["fecha_inicio"],
        "fecha_fin": filtros["fecha_fin"],
        "subcentro": filtros["subcentro"],
    }
    with st.spinner(""):
        por_linea = safe_api_call(api_client.get_ant_por_linea, **ln_params)
    if por_linea:
        fig = go.Figure(go.Bar(
            x=[d["linea"] for d in por_linea],
            y=[d["monto"] for d in por_linea],
            text=[format_money(d["monto"]) for d in por_linea],
            textposition="outside",
            marker=dict(color=PALETTE[:len(por_linea)]),
        ))
        fig.update_layout(xaxis_title="", yaxis_title="Monto Total ($)")
        st.plotly_chart(styled_chart(fig, 380), use_container_width=True)

        with st.expander("Ver detalle por línea"):
            detail_table(
                por_linea,
                {"linea": "Línea", "cantidad": "Cantidad", "monto": "Monto"},
                money_cols={"monto"},
            )
    elif por_linea is not None:
        st.info("Sin datos")

with col_m:
    st.subheader("Distribución de Montos")
    with st.spinner(""):
        dist = safe_api_call(api_client.get_ant_distribucion_montos, **params)
    if dist:
        fig = go.Figure(go.Bar(
            x=[d["rango"] for d in dist],
            y=[d["cantidad"] for d in dist],
            text=[str(d["cantidad"]) for d in dist],
            textposition="outside",
            marker=dict(color=["#e9ecef", "#dee2e6", "#adb5bd", "#868e96", "#495057"]),
        ))
        fig.update_layout(xaxis_title="", yaxis_title="Cantidad")
        st.plotly_chart(styled_chart(fig, 380), use_container_width=True)

        with st.expander("Ver montos por rango"):
            detail_table(
                dist,
                {"rango": "Rango", "cantidad": "Cantidad", "monto": "Monto Acumulado"},
                money_cols={"monto"},
            )
    elif dist is not None:
        st.info("Sin datos")
