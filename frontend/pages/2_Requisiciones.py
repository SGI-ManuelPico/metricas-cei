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

st.set_page_config(page_title="Requisiciones - CEI", page_icon="📦", layout="wide")
inject_css()

st.title("📦 Requisiciones")
st.caption("Seguimiento de requisiciones de compra por prioridad, tipo y estado")

filtros = render_sidebar_filters(show_estado=True, estado_source="requisicion")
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
    mensual = safe_api_call(api_client.get_req_mensual, **params)

if mensual:
    fig = go.Figure(go.Bar(
        x=[d["mes"] for d in mensual],
        y=[d["cantidad"] for d in mensual],
        text=[str(d["cantidad"]) for d in mensual],
        textposition="outside",
        marker_color=PALETTE[1],
        opacity=0.8,
    ))
    fig.update_layout(xaxis_title="", yaxis_title="Cantidad", bargap=0.3)
    st.plotly_chart(styled_chart(fig, 370), use_container_width=True)
elif mensual is not None:
    st.info("Sin datos para el período seleccionado")

st.divider()

# ── Por prioridad + Por tipo ──────────────────────────────────────────
col_p, col_t = st.columns(2)

with col_p:
    st.subheader("Por Prioridad")
    with st.spinner(""):
        por_prio = safe_api_call(api_client.get_req_por_prioridad, **params)
    if por_prio:
        colors = {"Alta": "#FF6B6B", "Media": "#FFC75F", "Baja": "#00C9A7", "Sin prioridad": "#adb5bd"}
        fig = px.pie(por_prio, values="cantidad", names="prioridad", hole=0.45,
                     color="prioridad", color_discrete_map=colors)
        fig.update_traces(textposition="outside", textinfo="label+percent+value", textfont_size=12)
        st.plotly_chart(styled_chart(fig, 370), use_container_width=True)
    elif por_prio is not None:
        st.info("Sin datos")

with col_t:
    st.subheader("Por Tipo")
    with st.spinner(""):
        por_tipo = safe_api_call(api_client.get_req_por_tipo, **params)
    if por_tipo:
        fig = px.pie(por_tipo, values="cantidad", names="tipo", color_discrete_sequence=PALETTE, hole=0.45)
        fig.update_traces(textposition="outside", textinfo="label+percent+value", textfont_size=12)
        st.plotly_chart(styled_chart(fig, 370), use_container_width=True)
    elif por_tipo is not None:
        st.info("Sin datos")

st.divider()

# ── Por estado ────────────────────────────────────────────────────────
st.subheader("Por Estado")
params_no_estado = {k: v for k, v in params.items() if k != "estados"}
with st.spinner(""):
    por_estado = safe_api_call(api_client.get_req_por_estado, **params_no_estado)

if por_estado:
    fig = go.Figure(go.Bar(
        x=[d["estado"] for d in por_estado],
        y=[d["cantidad"] for d in por_estado],
        text=[str(d["cantidad"]) for d in por_estado],
        textposition="outside",
        marker=dict(
            color=[d["cantidad"] for d in por_estado],
            colorscale=[[0, "#ffa8a8"], [1, "#c92a2a"]],
        ),
    ))
    fig.update_layout(xaxis_tickangle=-35, xaxis_title="", yaxis_title="Cantidad")
    st.plotly_chart(styled_chart(fig, 400), use_container_width=True)
elif por_estado is not None:
    st.info("Sin datos")

st.divider()

# ── Tasa de aprobación ────────────────────────────────────────────────
st.subheader("Tasa de Aprobación / Rechazo Mensual")
tasa_params = {k: v for k, v in params.items() if k not in ("estados",)}
with st.spinner(""):
    tasa = safe_api_call(api_client.get_req_tasa_aprobacion, **tasa_params)

if tasa:
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=[d["mes"] for d in tasa],
        y=[d["aprobadas"] for d in tasa],
        name="Aprobadas",
        marker_color=PALETTE[2],
    ))
    fig.add_trace(go.Bar(
        x=[d["mes"] for d in tasa],
        y=[d["rechazadas"] for d in tasa],
        name="Rechazadas",
        marker_color=PALETTE[1],
    ))
    fig.add_trace(go.Scatter(
        x=[d["mes"] for d in tasa],
        y=[d["pct_aprobacion"] for d in tasa],
        name="% Aprobación",
        mode="lines+markers",
        line=dict(color=PALETTE[0], width=2.5, dash="dot"),
        marker=dict(size=6),
        yaxis="y2",
    ))
    fig.update_layout(
        barmode="stack",
        yaxis=dict(title="Cantidad", side="left"),
        yaxis2=dict(title="% Aprobación", side="right", overlaying="y", showgrid=False, range=[0, 100]),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        xaxis_title="",
    )
    st.plotly_chart(styled_chart(fig, 400), use_container_width=True)
elif tasa is not None:
    st.info("Sin datos")
