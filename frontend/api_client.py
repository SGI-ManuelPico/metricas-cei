import os

import requests

BASE_URL = os.getenv("API_URL", "http://localhost:8000")


def _get(path: str, params: dict | None = None) -> dict | list:
    params = {k: v for k, v in (params or {}).items() if v is not None}
    expanded: dict[str, str | list[str]] = {}
    for k, v in params.items():
        if isinstance(v, list):
            expanded[k] = v
        else:
            expanded[k] = str(v)
    resp = requests.get(f"{BASE_URL}{path}", params=expanded, timeout=30)
    resp.raise_for_status()
    return resp.json()


# --- Filtros ---

def get_lineas_negocio() -> list[dict]:
    return _get("/api/filtros/lineas_negocio")


def get_subcentros(linea: str | None = None) -> list[dict]:
    return _get("/api/filtros/subcentros", {"linea": linea})


def get_estados_solicitud() -> list[dict]:
    return _get("/api/filtros/estados_solicitud")


def get_estados_requisicion() -> list[dict]:
    return _get("/api/filtros/estados_requisicion")


def get_estados_ordencompra() -> list[dict]:
    return _get("/api/filtros/estados_ordencompra")


def get_rangos_precio() -> list[dict]:
    return _get("/api/filtros/rangos_precio")


# --- Overview ---

def get_overview_totales(fecha_inicio=None, fecha_fin=None, lineas=None) -> dict:
    return _get("/api/overview/totales", {
        "fecha_inicio": fecha_inicio,
        "fecha_fin": fecha_fin,
        "lineas": lineas,
    })


def get_overview_tendencia(fecha_inicio=None, fecha_fin=None, lineas=None) -> dict:
    return _get("/api/overview/tendencia_mensual", {
        "fecha_inicio": fecha_inicio,
        "fecha_fin": fecha_fin,
        "lineas": lineas,
    })


def get_overview_por_linea(fecha_inicio=None, fecha_fin=None, lineas=None) -> dict:
    return _get("/api/overview/por_linea", {
        "fecha_inicio": fecha_inicio,
        "fecha_fin": fecha_fin,
        "lineas": lineas,
    })


def get_overview_por_estado(fecha_inicio=None, fecha_fin=None, lineas=None) -> dict:
    return _get("/api/overview/por_estado", {
        "fecha_inicio": fecha_inicio,
        "fecha_fin": fecha_fin,
        "lineas": lineas,
    })


def get_overview_top_proveedores(fecha_inicio=None, fecha_fin=None, lineas=None, top_n=10) -> list:
    return _get("/api/overview/top_proveedores", {
        "fecha_inicio": fecha_inicio,
        "fecha_fin": fecha_fin,
        "lineas": lineas,
        "top_n": top_n,
    })


def get_overview_funnel(fecha_inicio=None, fecha_fin=None, lineas=None) -> dict:
    return _get("/api/overview/funnel", {
        "fecha_inicio": fecha_inicio,
        "fecha_fin": fecha_fin,
        "lineas": lineas,
    })


def get_overview_concentracion(fecha_inicio=None, fecha_fin=None, lineas=None) -> dict:
    return _get("/api/overview/concentracion_proveedores", {
        "fecha_inicio": fecha_inicio,
        "fecha_fin": fecha_fin,
        "lineas": lineas,
    })


# --- Órdenes de Compra ---

def get_odc_mensual(**kwargs) -> list:
    return _get("/api/ordenes-compra/mensual", kwargs)


def get_odc_por_tipo(**kwargs) -> list:
    return _get("/api/ordenes-compra/por_tipo", kwargs)


def get_odc_por_forma_pago(**kwargs) -> list:
    return _get("/api/ordenes-compra/por_forma_pago", kwargs)


def get_odc_top_proveedores(**kwargs) -> list:
    return _get("/api/ordenes-compra/top_proveedores", kwargs)


def get_odc_ordenes_proveedor(nit: str, **kwargs) -> list:
    return _get(f"/api/ordenes-compra/proveedores/{nit}/ordenes", kwargs)


def get_odc_por_estado(**kwargs) -> list:
    return _get("/api/ordenes-compra/por_estado", kwargs)


def get_odc_distribucion_montos(**kwargs) -> list:
    return _get("/api/ordenes-compra/distribucion_montos", kwargs)


def get_odc_lead_time(**kwargs) -> list:
    return _get("/api/ordenes-compra/lead_time", kwargs)


def get_odc_por_linea(**kwargs) -> list:
    return _get("/api/ordenes-compra/por_linea", kwargs)


# --- Solicitudes ---

def get_sol_mensual(**kwargs) -> list:
    return _get("/api/solicitudes/mensual", kwargs)


def get_sol_por_tipo(**kwargs) -> list:
    return _get("/api/solicitudes/por_tipo", kwargs)


def get_sol_por_estado(**kwargs) -> list:
    return _get("/api/solicitudes/por_estado", kwargs)


def get_sol_tasa_aprobacion(**kwargs) -> list:
    return _get("/api/solicitudes/tasa_aprobacion", kwargs)


def get_sol_por_linea(**kwargs) -> list:
    return _get("/api/solicitudes/por_linea", kwargs)


# --- Requisiciones ---

def get_req_mensual(**kwargs) -> list:
    return _get("/api/requisiciones/mensual", kwargs)


def get_req_por_prioridad(**kwargs) -> list:
    return _get("/api/requisiciones/por_prioridad", kwargs)


def get_req_por_estado(**kwargs) -> list:
    return _get("/api/requisiciones/por_estado", kwargs)


def get_req_por_tipo(**kwargs) -> list:
    return _get("/api/requisiciones/por_tipo", kwargs)


def get_req_tasa_aprobacion(**kwargs) -> list:
    return _get("/api/requisiciones/tasa_aprobacion", kwargs)


# --- Anticipos ---

def get_ant_mensual(**kwargs) -> list:
    return _get("/api/anticipos/mensual", kwargs)


def get_ant_por_estado(**kwargs) -> list:
    return _get("/api/anticipos/por_estado", kwargs)


def get_ant_top_destinos(**kwargs) -> list:
    return _get("/api/anticipos/top_destinos", kwargs)


def get_ant_por_linea(**kwargs) -> list:
    return _get("/api/anticipos/por_linea", kwargs)


def get_ant_distribucion_montos(**kwargs) -> list:
    return _get("/api/anticipos/distribucion_montos", kwargs)
