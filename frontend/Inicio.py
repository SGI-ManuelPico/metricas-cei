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

st.set_page_config(page_title="Inicio - CEI", page_icon="📊", layout="wide")
inject_css()

st.title("📊 Inicio")
st.caption("Resumen general de gestión de compras y anticipos")

filtros = render_sidebar_filters()
f_params = {
    "fecha_inicio": filtros["fecha_inicio"],
    "fecha_fin": filtros["fecha_fin"],
    "lineas": filtros["lineas"],
}

# ── KPIs ──────────────────────────────────────────────────────────────
with st.spinner("Cargando indicadores..."):
    totales = safe_api_call(api_client.get_overview_totales, **f_params)

if totales:
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Solicitudes", f"{totales.get('solicitud', 0):,}")
    with col2:
        st.metric("Requisiciones", f"{totales.get('requisicion', 0):,}")
    with col3:
        st.metric("Órdenes de Compra", f"{totales.get('ordencompra', 0):,}")
    with col4:
        st.metric("Anticipos", f"{totales.get('anticipo', 0):,}")

    col_m1, col_m2, col_m3 = st.columns([2, 2, 1])
    with col_m1:
        st.metric("💰 Monto ODC", format_money(totales.get("ordencompra_monto", 0)))
    with col_m2:
        st.metric("💰 Monto Anticipos", format_money(totales.get("anticipo_monto", 0)))
    with col_m3:
        total_gasto = totales.get("ordencompra_monto", 0) + totales.get("anticipo_monto", 0)
        st.metric("💰 Total", format_money(total_gasto))

st.divider()

# ── Tendencia mensual ─────────────────────────────────────────────────
st.subheader("Tendencia mensual")
with st.spinner("Cargando tendencia..."):
    tendencia = safe_api_call(api_client.get_overview_tendencia, **f_params)

if tendencia:
    nombres = {
        "solicitud": "Solicitudes",
        "requisicion": "Requisiciones",
        "ordencompra": "Órdenes de Compra",
        "anticipo": "Anticipos",
    }
    fig_tend = go.Figure()
    for i, (key, label) in enumerate(nombres.items()):
        data = tendencia.get(key, [])
        if data:
            fig_tend.add_trace(go.Scatter(
                x=[d["mes"] for d in data],
                y=[d["total"] for d in data],
                mode="lines+markers",
                name=label,
                line=dict(color=PALETTE[i], width=2.5),
                marker=dict(size=6),
            ))
    fig_tend.update_layout(
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        xaxis_title="",
        yaxis_title="Cantidad",
    )
    st.plotly_chart(styled_chart(fig_tend, 380), use_container_width=True)

st.divider()

# ── Distribución por línea + por estado ───────────────────────────────
col_l, col_e = st.columns(2)

with col_l:
    st.subheader("Por Línea de Negocio")
    with st.spinner(""):
        por_linea = safe_api_call(api_client.get_overview_por_linea, **f_params)

    if por_linea:
        tab_sol, tab_req, tab_odc, tab_ant = st.tabs(["Solicitudes", "Requisiciones", "ODC", "Anticipos"])
        tabs_map = {"solicitud": tab_sol, "requisicion": tab_req, "ordencompra": tab_odc, "anticipo": tab_ant}
        for key, tab in tabs_map.items():
            with tab:
                data = por_linea.get(key, [])
                if data:
                    fig = px.pie(data, values="total", names="linea", color_discrete_sequence=PALETTE, hole=0.4)
                    fig.update_traces(textposition="outside", textinfo="label+percent", textfont_size=11)
                    st.plotly_chart(styled_chart(fig, 320), use_container_width=True)
                else:
                    st.info("Sin datos para el período seleccionado")

with col_e:
    st.subheader("Por Estado")
    with st.spinner(""):
        por_estado = safe_api_call(api_client.get_overview_por_estado, **f_params)

    if por_estado:
        tab_sol2, tab_req2, tab_odc2, tab_ant2 = st.tabs(["Solicitudes", "Requisiciones", "ODC", "Anticipos"])
        tabs_map2 = {"solicitud": tab_sol2, "requisicion": tab_req2, "ordencompra": tab_odc2, "anticipo": tab_ant2}
        for key, tab in tabs_map2.items():
            with tab:
                data = por_estado.get(key, [])
                if data:
                    fig = px.bar(
                        data, x="estado", y="total", color="estado",
                        color_discrete_sequence=PALETTE, text="total",
                    )
                    fig.update_layout(showlegend=False, xaxis_tickangle=-35, xaxis_title="", yaxis_title="")
                    fig.update_traces(textposition="outside", textfont_size=11)
                    st.plotly_chart(styled_chart(fig, 320), use_container_width=True)
                else:
                    st.info("Sin datos para el período seleccionado")

st.divider()

# ── Top proveedores + Concentración ──────────────────────────────────
col_p, col_c = st.columns(2)

with col_p:
    st.subheader("Top 10 Proveedores (ODC)")
    with st.spinner(""):
        top_prov = safe_api_call(api_client.get_overview_top_proveedores, **f_params)

    if top_prov:
        fig_prov = go.Figure(go.Bar(
            y=[p["nombre"] for p in top_prov],
            x=[p["monto_total"] for p in top_prov],
            orientation="h",
            text=[format_money(p["monto_total"]) for p in top_prov],
            textposition="outside",
            marker=dict(
                color=[p["monto_total"] for p in top_prov],
                colorscale=[[0, "#a5d8ff"], [1, "#1971c2"]],
            ),
        ))
        fig_prov.update_layout(yaxis=dict(autorange="reversed"), xaxis_title="", yaxis_title="")
        st.plotly_chart(styled_chart(fig_prov, 420), use_container_width=True)
    else:
        st.info("Sin datos de proveedores")

with col_c:
    st.subheader("Concentración de Proveedores")
    with st.spinner(""):
        conc = safe_api_call(api_client.get_overview_concentracion, **f_params)

    if conc:
        col_c1, col_c2, col_c3 = st.columns(3)
        with col_c1:
            st.metric("Índice HHI", f"{conc['hhi']:,.0f}")
        with col_c2:
            st.metric("Top 3 (%)", f"{conc['top3_pct']:.1f}%")
        with col_c3:
            st.metric("Proveedores", f"{conc['total_proveedores']}")

