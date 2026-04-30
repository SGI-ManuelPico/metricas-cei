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

st.set_page_config(page_title="Órdenes de Compra - CEI", page_icon="🛒", layout="wide")
inject_css()

st.title("🛒 Órdenes de Compra")
st.caption("Análisis detallado de órdenes de compra por período, tipo, proveedor y más")

filtros = render_sidebar_filters(show_estado=True, estado_source="ordencompra", show_rango_precio=True, show_tipo_odc=True)

params = {
    "fecha_inicio": filtros["fecha_inicio"],
    "fecha_fin": filtros["fecha_fin"],
    "lineas": filtros["lineas"],
    "estados": filtros["estados"],
    "subcentro": filtros["subcentro"],
    "rango_min": filtros["rango_min"],
    "rango_max": filtros["rango_max"],
    "tipo_odc": filtros["tipo_odc"],
}


def _selected_point_value(chart_event, key: str):
    selection = getattr(chart_event, "selection", None)
    points = getattr(selection, "points", None) if selection is not None else None
    if points is None and isinstance(chart_event, dict):
        points = chart_event.get("selection", {}).get("points", [])
    if not points:
        return None
    point = points[0]
    if isinstance(point, dict):
        return point.get(key)
    return getattr(point, key, None)


@st.dialog("Órdenes de compra del proveedor", width="large")
def render_provider_orders_dialog(provider: dict, filters: dict):
    st.markdown(f"**{provider['nombre']}**")
    st.caption(f"NIT: {provider['nit']}")

    orders = safe_api_call(
        api_client.get_odc_ordenes_proveedor,
        provider["nit"],
        **filters,
        limit=100,
    )
    if not orders:
        st.info("No se encontraron órdenes para este proveedor con los filtros actuales.")
        return

    total = sum(order["monto"] for order in orders)
    st.caption(f"{len(orders)} órdenes encontradas · Monto acumulado: {format_money(total)}")
    detail_table(
        orders,
        {
            "id": "ID",
            "clase": "Clase",
            "fecha_creacion": "Fecha creación",
            "estado": "Estado",
            "tipo": "Tipo",
            "subcentro": "Subcentro",
            "monto": "Monto",
            "observaciones": "Observaciones",
        },
        money_cols={"monto"},
    )


# ── Conteo y monto mensual (doble eje) ────────────────────────────────
st.subheader("Evolución Mensual")

with st.spinner("Cargando datos mensuales..."):
    mensual = safe_api_call(api_client.get_odc_mensual, **params)

if mensual:
    fig_mensual = go.Figure()
    fig_mensual.add_trace(go.Bar(
        x=[d["mes"] for d in mensual],
        y=[d["cantidad"] for d in mensual],
        name="Cantidad",
        marker_color=PALETTE[0],
        opacity=0.7,
        yaxis="y",
        text=[str(d["cantidad"]) for d in mensual],
        textposition="outside",
        textfont_size=10,
    ))
    fig_mensual.add_trace(go.Scatter(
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
    fig_mensual.update_layout(
        yaxis=dict(title="Cantidad", side="left"),
        yaxis2=dict(title="Monto ($)", side="right", overlaying="y", showgrid=False),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        xaxis_title="",
        bargap=0.3,
    )
    st.plotly_chart(styled_chart(fig_mensual, 400), use_container_width=True)
elif mensual is not None:
    st.info("Sin datos para el período seleccionado")

st.divider()

# ── Por tipo + Forma de pago ──────────────────────────────────────────
col_t, col_fp = st.columns(2)

with col_t:
    st.subheader("Por Tipo de Orden")
    with st.spinner(""):
        por_tipo = safe_api_call(api_client.get_odc_por_tipo, **params)

    if por_tipo:
        fig_tipo = go.Figure(go.Bar(
            x=[d["tipo"] for d in por_tipo],
            y=[d["cantidad"] for d in por_tipo],
            text=[str(d["cantidad"]) for d in por_tipo],
            textposition="outside",
            marker=dict(
                color=[d["cantidad"] for d in por_tipo],
                colorscale=[[0, "#a5d8ff"], [1, "#1971c2"]],
            ),
        ))
        fig_tipo.update_layout(xaxis_tickangle=-40, xaxis_title="", yaxis_title="Cantidad")
        st.plotly_chart(styled_chart(fig_tipo, 400), use_container_width=True)

        with st.expander("Ver detalle por tipo"):
            detail_table(
                por_tipo,
                {"tipo": "Tipo", "cantidad": "Cantidad", "monto": "Monto"},
                money_cols={"monto"},
            )
    elif por_tipo is not None:
        st.info("Sin datos")

with col_fp:
    st.subheader("Por Forma de Pago")
    with st.spinner(""):
        por_fp = safe_api_call(api_client.get_odc_por_forma_pago, **params)

    if por_fp:
        fig_fp = px.pie(por_fp, values="cantidad", names="forma_pago", color_discrete_sequence=PALETTE, hole=0.45)
        fig_fp.update_traces(textposition="outside", textinfo="label+percent", textfont_size=11)
        st.plotly_chart(styled_chart(fig_fp, 400), use_container_width=True)
    elif por_fp is not None:
        st.info("Sin datos")

st.divider()

# ── Top proveedores ───────────────────────────────────────────────────
st.subheader("Top 10 Proveedores por Monto")
with st.spinner(""):
    top_prov = safe_api_call(api_client.get_odc_top_proveedores, **params)

if top_prov:
    fig_prov = go.Figure(go.Bar(
        y=[p["nombre"] for p in top_prov],
        x=[p["monto_total"] for p in top_prov],
        customdata=[p["nit"] for p in top_prov],
        orientation="h",
        text=[f"{format_money(p['monto_total'])}  ({p['num_ordenes']} ODC)" for p in top_prov],
        textposition="outside",
        marker=dict(
            color=[p["monto_total"] for p in top_prov],
            colorscale=[[0, "#c3fae8"], [1, "#099268"]],
        ),
    ))
    fig_prov.update_layout(
        yaxis=dict(autorange="reversed"),
        xaxis_title="",
        yaxis_title="",
        clickmode="event+select",
    )
    st.caption("Haz click sobre una barra para ver las órdenes de compra de ese proveedor.")
    provider_event = st.plotly_chart(
        styled_chart(fig_prov, 450),
        width="stretch",
        key="top_proveedores_chart",
        on_select="rerun",
        selection_mode="points",
    )
    selected_nit = _selected_point_value(provider_event, "customdata")
    if isinstance(selected_nit, list):
        selected_nit = selected_nit[0] if selected_nit else None
    if selected_nit:
        selected_provider = next((p for p in top_prov if str(p["nit"]) == str(selected_nit)), None)
        if selected_provider:
            render_provider_orders_dialog(selected_provider, params)
elif top_prov is not None:
    st.info("Sin datos de proveedores")

st.divider()

# ── Por estado + distribución de montos ───────────────────────────────
col_e, col_d = st.columns(2)

with col_e:
    st.subheader("Por Estado")
    params_no_estado = {k: v for k, v in params.items() if k != "estados"}
    with st.spinner(""):
        por_estado = safe_api_call(api_client.get_odc_por_estado, **params_no_estado)

    if por_estado:
        fig_estado = go.Figure(go.Bar(
            x=[d["estado"] for d in por_estado],
            y=[d["cantidad"] for d in por_estado],
            text=[str(d["cantidad"]) for d in por_estado],
            textposition="outside",
            marker=dict(color=PALETTE[:len(por_estado)]),
        ))
        fig_estado.update_layout(xaxis_tickangle=-35, xaxis_title="", yaxis_title="Cantidad")
        st.plotly_chart(styled_chart(fig_estado, 380), use_container_width=True)

        with st.expander("Ver montos por estado"):
            detail_table(
                por_estado,
                {"estado": "Estado", "cantidad": "Cantidad", "monto": "Monto"},
                money_cols={"monto"},
            )
    elif por_estado is not None:
        st.info("Sin datos")

with col_d:
    st.subheader("Distribución de Montos")
    params_no_rango = {k: v for k, v in params.items() if k not in ("rango_min", "rango_max")}
    with st.spinner(""):
        dist = safe_api_call(api_client.get_odc_distribucion_montos, **params_no_rango)

    if dist:
        fig_dist = go.Figure(go.Bar(
            x=[d["rango"] for d in dist],
            y=[d["cantidad"] for d in dist],
            text=[str(d["cantidad"]) for d in dist],
            textposition="outside",
            marker=dict(color=["#e9ecef", "#dee2e6", "#adb5bd", "#868e96", "#495057"]),
        ))
        fig_dist.update_layout(xaxis_title="", yaxis_title="Cantidad de ODC")
        st.plotly_chart(styled_chart(fig_dist, 380), use_container_width=True)

        with st.expander("Ver montos por rango"):
            detail_table(
                dist,
                {"rango": "Rango", "cantidad": "Cantidad", "monto": "Monto Acumulado"},
                money_cols={"monto"},
            )
    elif dist is not None:
        st.info("Sin datos")

st.divider()

# ── Lead time + por línea ─────────────────────────────────────────────
col_lt, col_ln = st.columns(2)

with col_lt:
    st.subheader("Tiempo Creación → Aprobación")
    lt_params = {
        "fecha_inicio": filtros["fecha_inicio"],
        "fecha_fin": filtros["fecha_fin"],
        "lineas": filtros["lineas"],
        "subcentro": filtros["subcentro"],
        "tipo_odc": filtros["tipo_odc"],
    }
    with st.spinner(""):
        lead_time = safe_api_call(api_client.get_odc_lead_time, **lt_params)

    if lead_time:
        fig_lt = go.Figure()
        fig_lt.add_trace(go.Scatter(
            x=[d["mes"] for d in lead_time],
            y=[d["dias_promedio"] for d in lead_time],
            mode="lines+markers",
            name="Promedio",
            line=dict(color=PALETTE[2], width=3),
            marker=dict(size=7),
            fill="tozeroy",
            fillcolor="rgba(0,201,167,0.08)",
        ))
        fig_lt.add_trace(go.Scatter(
            x=[d["mes"] for d in lead_time],
            y=[d["dias_max"] for d in lead_time],
            mode="lines",
            name="Máximo",
            line=dict(color=PALETTE[1], dash="dot", width=1.5),
        ))
        fig_lt.update_layout(
            xaxis_title="", yaxis_title="Días",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        )
        st.plotly_chart(styled_chart(fig_lt, 380), use_container_width=True)
    elif lead_time is not None:
        st.info("Sin datos de lead time")

with col_ln:
    st.subheader("Por Línea de Negocio")
    ln_params = {
        "fecha_inicio": filtros["fecha_inicio"],
        "fecha_fin": filtros["fecha_fin"],
        "estados": filtros["estados"],
        "subcentro": filtros["subcentro"],
        "rango_min": filtros["rango_min"],
        "rango_max": filtros["rango_max"],
        "tipo_odc": filtros["tipo_odc"],
    }
    with st.spinner(""):
        por_linea = safe_api_call(api_client.get_odc_por_linea, **ln_params)

    if por_linea:
        fig_ln = go.Figure(go.Bar(
            x=[d["linea"] for d in por_linea],
            y=[d["monto"] for d in por_linea],
            text=[format_money(d["monto"]) for d in por_linea],
            textposition="outside",
            marker=dict(color=PALETTE[:len(por_linea)]),
        ))
        fig_ln.update_layout(xaxis_title="", yaxis_title="Monto Total ($)")
        st.plotly_chart(styled_chart(fig_ln, 380), use_container_width=True)

        with st.expander("Ver detalle por línea"):
            detail_table(
                por_linea,
                {"linea": "Línea", "cantidad": "Cantidad", "monto": "Monto"},
                money_cols={"monto"},
            )
    elif por_linea is not None:
        st.info("Sin datos")
