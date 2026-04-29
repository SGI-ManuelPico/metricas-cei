import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import api_client
from components import (
    PALETTE,
    inject_css,
    render_sidebar_filters,
    safe_api_call,
    styled_chart,
)

st.set_page_config(page_title="Solicitudes - CEI", page_icon="📋", layout="wide")
inject_css()

st.title("📋 Solicitudes")
st.caption("Seguimiento de solicitudes de activos y dotación")

filtros = render_sidebar_filters(show_estado=True, estado_source="solicitud")
params = {
    "fecha_inicio": filtros["fecha_inicio"],
    "fecha_fin": filtros["fecha_fin"],
    "lineas": filtros["lineas"],
    "estados": filtros["estados"],
    "subcentro": filtros["subcentro"],
}

# ── Conteo mensual ────────────────────────────────────────────────────
st.subheader("Evolución Mensual")
with st.spinner("Cargando..."):
    mensual = safe_api_call(api_client.get_sol_mensual, **params)

if mensual:
    fig = go.Figure(go.Bar(
        x=[d["mes"] for d in mensual],
        y=[d["cantidad"] for d in mensual],
        text=[str(d["cantidad"]) for d in mensual],
        textposition="outside",
        marker_color=PALETTE[0],
        opacity=0.8,
    ))
    fig.update_layout(xaxis_title="", yaxis_title="Cantidad", bargap=0.3)
    st.plotly_chart(styled_chart(fig, 370), use_container_width=True)
elif mensual is not None:
    st.info("Sin datos para el período seleccionado")

st.divider()

# ── Por tipo + Por estado ─────────────────────────────────────────────
col_t, col_e = st.columns(2)

with col_t:
    st.subheader("Por Tipo de Solicitud")
    with st.spinner(""):
        por_tipo = safe_api_call(api_client.get_sol_por_tipo, **params)
    if por_tipo:
        fig = px.pie(por_tipo, values="cantidad", names="tipo", color_discrete_sequence=PALETTE, hole=0.45)
        fig.update_traces(textposition="outside", textinfo="label+percent+value", textfont_size=12)
        st.plotly_chart(styled_chart(fig, 350), use_container_width=True)
    elif por_tipo is not None:
        st.info("Sin datos")

with col_e:
    st.subheader("Por Estado")
    params_no_estado = {k: v for k, v in params.items() if k != "estados"}
    with st.spinner(""):
        por_estado = safe_api_call(api_client.get_sol_por_estado, **params_no_estado)
    if por_estado:
        fig = go.Figure(go.Bar(
            x=[d["estado"] for d in por_estado],
            y=[d["cantidad"] for d in por_estado],
            text=[str(d["cantidad"]) for d in por_estado],
            textposition="outside",
            marker=dict(color=PALETTE[:len(por_estado)]),
        ))
        fig.update_layout(xaxis_tickangle=-30, xaxis_title="", yaxis_title="Cantidad")
        st.plotly_chart(styled_chart(fig, 350), use_container_width=True)
    elif por_estado is not None:
        st.info("Sin datos")

st.divider()

# ── Tasa de aprobación + Por línea ────────────────────────────────────
col_a, col_l = st.columns(2)

with col_a:
    st.subheader("Tasa de Aprobación / Rechazo")
    tasa_params = {k: v for k, v in params.items() if k not in ("estados",)}
    with st.spinner(""):
        tasa = safe_api_call(api_client.get_sol_tasa_aprobacion, **tasa_params)
    if tasa:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=[d["mes"] for d in tasa],
            y=[d["pct_aprobacion"] for d in tasa],
            mode="lines+markers", name="% Aprobación",
            line=dict(color=PALETTE[2], width=2.5), marker=dict(size=6),
            fill="tozeroy", fillcolor="rgba(0,201,167,0.08)",
        ))
        fig.add_trace(go.Scatter(
            x=[d["mes"] for d in tasa],
            y=[d["pct_rechazo"] for d in tasa],
            mode="lines+markers", name="% Rechazo",
            line=dict(color=PALETTE[1], width=2.5), marker=dict(size=6),
        ))
        fig.update_layout(
            yaxis_title="%", xaxis_title="",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        )
        st.plotly_chart(styled_chart(fig, 370), use_container_width=True)
    elif tasa is not None:
        st.info("Sin datos")

with col_l:
    st.subheader("Por Línea de Negocio")
    ln_params = {
        "fecha_inicio": filtros["fecha_inicio"],
        "fecha_fin": filtros["fecha_fin"],
        "estados": filtros["estados"],
        "subcentro": filtros["subcentro"],
    }
    with st.spinner(""):
        por_linea = safe_api_call(api_client.get_sol_por_linea, **ln_params)
    if por_linea:
        fig = go.Figure(go.Bar(
            x=[d["linea"] for d in por_linea],
            y=[d["cantidad"] for d in por_linea],
            text=[str(d["cantidad"]) for d in por_linea],
            textposition="outside",
            marker=dict(color=PALETTE[:len(por_linea)]),
        ))
        fig.update_layout(xaxis_title="", yaxis_title="Cantidad")
        st.plotly_chart(styled_chart(fig, 370), use_container_width=True)
    elif por_linea is not None:
        st.info("Sin datos")
