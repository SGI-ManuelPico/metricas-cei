"""Helpers to query both ordencompra and ordencompraservicio tables."""

from collections import defaultdict

from .database import fetch_all
from .models import ODC_TABLES, VALID_PREFIXES
from .query_helpers import (
    build_date_filter,
    build_estado_filter,
    build_linea_filter,
    build_subcentro_filter,
    build_where,
)


def _get_active_tables(tipo_odc: str | None) -> list[dict]:
    if tipo_odc and tipo_odc in ODC_TABLES:
        return [ODC_TABLES[tipo_odc]]
    return list(ODC_TABLES.values())


def _build_odc_frags(
    cfg: dict,
    lineas: list[str] | None,
    fecha_inicio: str | None,
    fecha_fin: str | None,
    estados: list[int] | None,
    subcentro: str | None,
    rango_min: float | None,
    rango_max: float | None,
    prefix: str = "",
) -> list[tuple[str, list]]:
    p = f"{prefix}." if prefix else ""
    frags = [
        build_linea_filter(f"{p}codigoSubcentroCostos", lineas),
        build_date_filter(f"{p}fechaCreacion", fecha_inicio, fecha_fin),
        build_estado_filter(f"{p}idEstado", estados),
        build_subcentro_filter(f"{p}codigoSubcentroCostos", subcentro),
    ]
    if rango_min is not None:
        frags.append((f"{p}subtotalSinIva >= %s", [rango_min]))
    if rango_max is not None:
        frags.append((f"{p}subtotalSinIva <= %s", [rango_max]))
    return frags


def query_odc_mensual(
    tipo_odc: str | None,
    lineas=None, fecha_inicio=None, fecha_fin=None,
    estados=None, subcentro=None, rango_min=None, rango_max=None,
) -> list[dict]:
    merged: dict[str, dict] = {}
    for cfg in _get_active_tables(tipo_odc):
        frags = _build_odc_frags(cfg, lineas, fecha_inicio, fecha_fin, estados, subcentro, rango_min, rango_max)
        where, params = build_where(frags)
        rows = fetch_all(
            f"SELECT CONCAT(YEAR(fechaCreacion), '-', LPAD(MONTH(fechaCreacion), 2, '0')) as mes, "
            f"COUNT(*) as cantidad, COALESCE(SUM(subtotalSinIva), 0) as monto "
            f"FROM {cfg['table']} {where} GROUP BY mes",
            tuple(params),
        )
        for r in rows:
            key = r["mes"]
            if key not in merged:
                merged[key] = {"mes": key, "cantidad": 0, "monto": 0.0}
            merged[key]["cantidad"] += r["cantidad"]
            merged[key]["monto"] += float(r["monto"])
    return sorted(merged.values(), key=lambda x: x["mes"])


def query_odc_por_tipo(
    tipo_odc: str | None,
    lineas=None, fecha_inicio=None, fecha_fin=None,
    estados=None, subcentro=None, rango_min=None, rango_max=None,
) -> list[dict]:
    result = []
    for cfg in _get_active_tables(tipo_odc):
        tipo_map = cfg["tipo_map"]
        frags = _build_odc_frags(cfg, lineas, fecha_inicio, fecha_fin, estados, subcentro, rango_min, rango_max)
        where, params = build_where(frags)
        rows = fetch_all(
            f"SELECT tipoOrden, COUNT(*) as cantidad, COALESCE(SUM(subtotalSinIva), 0) as monto "
            f"FROM {cfg['table']} {where} GROUP BY tipoOrden ORDER BY cantidad DESC",
            tuple(params),
        )
        for r in rows:
            try:
                tipo_name = tipo_map.get(int(r["tipoOrden"]), str(r["tipoOrden"])) if r["tipoOrden"] else "Sin tipo"
            except (ValueError, TypeError):
                tipo_name = str(r["tipoOrden"]) if r["tipoOrden"] else "Sin tipo"
            result.append({"tipo": tipo_name, "cantidad": r["cantidad"], "monto": float(r["monto"])})

    merged: dict[str, dict] = {}
    for item in result:
        key = item["tipo"]
        if key not in merged:
            merged[key] = {"tipo": key, "cantidad": 0, "monto": 0.0}
        merged[key]["cantidad"] += item["cantidad"]
        merged[key]["monto"] += item["monto"]
    return sorted(merged.values(), key=lambda x: x["cantidad"], reverse=True)


def query_odc_por_forma_pago(
    tipo_odc: str | None,
    lineas=None, fecha_inicio=None, fecha_fin=None,
    estados=None, subcentro=None, rango_min=None, rango_max=None,
) -> list[dict]:
    merged: dict[str, dict] = {}
    for cfg in _get_active_tables(tipo_odc):
        frags = _build_odc_frags(cfg, lineas, fecha_inicio, fecha_fin, estados, subcentro, rango_min, rango_max)
        where, params = build_where(frags)
        rows = fetch_all(
            f"SELECT COALESCE(formaPago, 'Sin especificar') as forma_pago, "
            f"COUNT(*) as cantidad, COALESCE(SUM(subtotalSinIva), 0) as monto "
            f"FROM {cfg['table']} {where} GROUP BY forma_pago ORDER BY cantidad DESC",
            tuple(params),
        )
        for r in rows:
            key = r["forma_pago"]
            if key not in merged:
                merged[key] = {"forma_pago": key, "cantidad": 0, "monto": 0.0}
            merged[key]["cantidad"] += r["cantidad"]
            merged[key]["monto"] += float(r["monto"])
    return sorted(merged.values(), key=lambda x: x["cantidad"], reverse=True)


def query_odc_top_proveedores(
    tipo_odc: str | None,
    lineas=None, fecha_inicio=None, fecha_fin=None,
    estados=None, subcentro=None, rango_min=None, rango_max=None,
    top_n: int = 10,
) -> list[dict]:
    merged: dict[str, dict] = {}
    for cfg in _get_active_tables(tipo_odc):
        nit_col = cfg["nit_col"]
        alias = "o"
        frags = _build_odc_frags(cfg, lineas, fecha_inicio, fecha_fin, estados, subcentro, rango_min, rango_max, prefix=alias)
        where, params = build_where(frags)
        rows = fetch_all(
            f"SELECT {alias}.{nit_col} as nit, "
            f"COALESCE(p.razonSocial, {alias}.{nit_col}) as nombre, "
            f"COUNT(*) as num_ordenes, "
            f"COALESCE(SUM({alias}.subtotalSinIva), 0) as monto_total "
            f"FROM {cfg['table']} {alias} "
            f"LEFT JOIN proveedor p ON {alias}.{nit_col} = p.nit "
            f"{where} "
            f"GROUP BY {alias}.{nit_col}, p.razonSocial",
            tuple(params),
        )
        for r in rows:
            nit = str(r["nit"])
            if nit not in merged:
                merged[nit] = {"nit": nit, "nombre": r["nombre"], "num_ordenes": 0, "monto_total": 0.0}
            merged[nit]["num_ordenes"] += r["num_ordenes"]
            merged[nit]["monto_total"] += float(r["monto_total"])

    ranked = sorted(merged.values(), key=lambda x: x["monto_total"], reverse=True)
    return ranked[:top_n]


def query_odc_ordenes_proveedor(
    nit: str,
    tipo_odc: str | None,
    lineas=None, fecha_inicio=None, fecha_fin=None,
    estados=None, subcentro=None, rango_min=None, rango_max=None,
    limit: int = 100,
) -> list[dict]:
    from .models import ESTADO_ORDENCOMPRA

    result = []
    for cfg in _get_active_tables(tipo_odc):
        nit_col = cfg["nit_col"]
        tipo_map = cfg["tipo_map"]
        alias = "o"
        frags = _build_odc_frags(cfg, lineas, fecha_inicio, fecha_fin, estados, subcentro, rango_min, rango_max, prefix=alias)
        frags.append((f"{alias}.{nit_col} = %s", [nit]))
        where, params = build_where(frags)
        rows = fetch_all(
            f"SELECT {alias}.id, {alias}.{nit_col} as nit, "
            f"COALESCE(p.razonSocial, {alias}.{nit_col}) as proveedor, "
            f"{alias}.fechaCreacion, {alias}.fechaAprobacion, {alias}.tipoOrden, "
            f"{alias}.formaPago, {alias}.subtotalSinIva, {alias}.idEstado, "
            f"{alias}.codigoSubcentroCostos, {alias}.observaciones "
            f"FROM {cfg['table']} {alias} "
            f"LEFT JOIN proveedor p ON {alias}.{nit_col} = p.nit "
            f"{where}",
            tuple(params),
        )
        for r in rows:
            try:
                tipo_name = tipo_map.get(int(r["tipoOrden"]), str(r["tipoOrden"])) if r["tipoOrden"] else "Sin tipo"
            except (ValueError, TypeError):
                tipo_name = str(r["tipoOrden"]) if r["tipoOrden"] else "Sin tipo"
            estado_name = ESTADO_ORDENCOMPRA.get(r["idEstado"], str(r["idEstado"])) if r["idEstado"] else "Sin estado"
            result.append({
                "id": r["id"],
                "clase": "Producto" if cfg["table"] == "ordencompra" else "Servicio",
                "nit": str(r["nit"]),
                "proveedor": r["proveedor"],
                "fecha_creacion": r["fechaCreacion"].isoformat() if r["fechaCreacion"] else None,
                "fecha_aprobacion": r["fechaAprobacion"].isoformat() if r["fechaAprobacion"] else None,
                "tipo": tipo_name,
                "forma_pago": r["formaPago"] or "Sin especificar",
                "estado": estado_name,
                "subcentro": r["codigoSubcentroCostos"],
                "monto": float(r["subtotalSinIva"] or 0),
                "observaciones": r["observaciones"] or "",
            })

    result.sort(key=lambda x: x["fecha_creacion"] or "", reverse=True)
    return result[:limit]


def query_odc_por_estado(
    tipo_odc: str | None,
    lineas=None, fecha_inicio=None, fecha_fin=None,
    subcentro=None, rango_min=None, rango_max=None,
) -> list[dict]:
    from .models import ESTADO_ORDENCOMPRA
    merged: dict[str, dict] = {}
    for cfg in _get_active_tables(tipo_odc):
        frags = [
            build_linea_filter("codigoSubcentroCostos", lineas),
            build_date_filter("fechaCreacion", fecha_inicio, fecha_fin),
            build_subcentro_filter("codigoSubcentroCostos", subcentro),
        ]
        if rango_min is not None:
            frags.append(("subtotalSinIva >= %s", [rango_min]))
        if rango_max is not None:
            frags.append(("subtotalSinIva <= %s", [rango_max]))
        where, params = build_where(frags)
        rows = fetch_all(
            f"SELECT idEstado as estado, COUNT(*) as cantidad, "
            f"COALESCE(SUM(subtotalSinIva), 0) as monto "
            f"FROM {cfg['table']} {where} GROUP BY estado ORDER BY cantidad DESC",
            tuple(params),
        )
        for r in rows:
            estado_name = ESTADO_ORDENCOMPRA.get(r["estado"], str(r["estado"])) if r["estado"] else "Sin estado"
            if estado_name not in merged:
                merged[estado_name] = {"estado": estado_name, "cantidad": 0, "monto": 0.0}
            merged[estado_name]["cantidad"] += r["cantidad"]
            merged[estado_name]["monto"] += float(r["monto"])
    return sorted(merged.values(), key=lambda x: x["cantidad"], reverse=True)


def query_odc_distribucion_montos(
    tipo_odc: str | None,
    lineas=None, fecha_inicio=None, fecha_fin=None,
    estados=None, subcentro=None,
) -> list[dict]:
    from .models import RANGOS_PRECIO
    result = []
    for label, lower, upper in RANGOS_PRECIO:
        total_cantidad = 0
        total_monto = 0.0
        for cfg in _get_active_tables(tipo_odc):
            frags = [
                build_linea_filter("codigoSubcentroCostos", lineas),
                build_date_filter("fechaCreacion", fecha_inicio, fecha_fin),
                build_estado_filter("idEstado", estados),
                build_subcentro_filter("codigoSubcentroCostos", subcentro),
                ("subtotalSinIva >= %s", [lower]),
            ]
            if upper != float("inf"):
                frags.append(("subtotalSinIva < %s", [upper]))
            where, params = build_where(frags)
            rows = fetch_all(
                f"SELECT COUNT(*) as cantidad, COALESCE(SUM(subtotalSinIva), 0) as monto "
                f"FROM {cfg['table']} {where}",
                tuple(params),
            )
            if rows:
                total_cantidad += rows[0]["cantidad"]
                total_monto += float(rows[0]["monto"])
        result.append({"rango": label, "cantidad": total_cantidad, "monto": total_monto})
    return result


def query_odc_lead_time(
    tipo_odc: str | None,
    lineas=None, fecha_inicio=None, fecha_fin=None, subcentro=None,
) -> list[dict]:
    merged: dict[str, dict] = {}
    for cfg in _get_active_tables(tipo_odc):
        frags = [
            build_linea_filter("codigoSubcentroCostos", lineas),
            build_date_filter("fechaCreacion", fecha_inicio, fecha_fin),
            build_subcentro_filter("codigoSubcentroCostos", subcentro),
            ("fechaAprobacion IS NOT NULL", []),
        ]
        where, params = build_where(frags)
        rows = fetch_all(
            f"SELECT CONCAT(YEAR(fechaCreacion), '-', LPAD(MONTH(fechaCreacion), 2, '0')) as mes, "
            f"AVG(DATEDIFF(fechaAprobacion, fechaCreacion)) as dias_promedio, "
            f"MIN(DATEDIFF(fechaAprobacion, fechaCreacion)) as dias_min, "
            f"MAX(DATEDIFF(fechaAprobacion, fechaCreacion)) as dias_max, "
            f"COUNT(*) as cantidad "
            f"FROM {cfg['table']} {where} GROUP BY mes",
            tuple(params),
        )
        for r in rows:
            key = r["mes"]
            if key not in merged:
                merged[key] = {"mes": key, "_sum": 0.0, "_count": 0, "dias_min": None, "dias_max": None}
            avg = float(r["dias_promedio"]) if r["dias_promedio"] else 0
            cnt = r["cantidad"]
            merged[key]["_sum"] += avg * cnt
            merged[key]["_count"] += cnt
            d_min = int(r["dias_min"]) if r["dias_min"] is not None else None
            d_max = int(r["dias_max"]) if r["dias_max"] is not None else None
            if d_min is not None:
                merged[key]["dias_min"] = min(merged[key]["dias_min"], d_min) if merged[key]["dias_min"] is not None else d_min
            if d_max is not None:
                merged[key]["dias_max"] = max(merged[key]["dias_max"], d_max) if merged[key]["dias_max"] is not None else d_max

    result = []
    for key in sorted(merged):
        m = merged[key]
        result.append({
            "mes": key,
            "dias_promedio": round(m["_sum"] / m["_count"], 1) if m["_count"] else 0,
            "dias_min": m["dias_min"] or 0,
            "dias_max": m["dias_max"] or 0,
            "cantidad": m["_count"],
        })
    return result


def query_odc_por_linea(
    tipo_odc: str | None,
    fecha_inicio=None, fecha_fin=None,
    estados=None, subcentro=None, rango_min=None, rango_max=None,
) -> list[dict]:
    from .models import LINEA_NEGOCIO_MAP
    merged: dict[str, dict] = {}
    for cfg in _get_active_tables(tipo_odc):
        frags = [
            build_linea_filter("codigoSubcentroCostos", None),
            build_date_filter("fechaCreacion", fecha_inicio, fecha_fin),
            build_estado_filter("idEstado", estados),
            build_subcentro_filter("codigoSubcentroCostos", subcentro),
        ]
        if rango_min is not None:
            frags.append(("subtotalSinIva >= %s", [rango_min]))
        if rango_max is not None:
            frags.append(("subtotalSinIva <= %s", [rango_max]))
        where, params = build_where(frags)
        rows = fetch_all(
            f"SELECT LEFT(codigoSubcentroCostos, 1) as prefijo, "
            f"COUNT(*) as cantidad, COALESCE(SUM(subtotalSinIva), 0) as monto "
            f"FROM {cfg['table']} {where} GROUP BY prefijo",
            tuple(params),
        )
        for r in rows:
            pref = r["prefijo"]
            if pref not in VALID_PREFIXES:
                continue
            name = LINEA_NEGOCIO_MAP.get(pref, pref)
            if name not in merged:
                merged[name] = {"linea": name, "cantidad": 0, "monto": 0.0}
            merged[name]["cantidad"] += r["cantidad"]
            merged[name]["monto"] += float(r["monto"])
    return sorted(merged.values(), key=lambda x: x["monto"], reverse=True)


def query_odc_totals(
    tipo_odc: str | None,
    lineas=None, fecha_inicio=None, fecha_fin=None,
) -> tuple[int, float]:
    total_count = 0
    total_monto = 0.0
    for cfg in _get_active_tables(tipo_odc):
        frags = [
            build_linea_filter("codigoSubcentroCostos", lineas),
            build_date_filter("fechaCreacion", fecha_inicio, fecha_fin),
        ]
        where, params = build_where(frags)
        rows = fetch_all(
            f"SELECT COUNT(*) as cnt, COALESCE(SUM(subtotalSinIva), 0) as monto "
            f"FROM {cfg['table']} {where}",
            tuple(params),
        )
        if rows:
            total_count += rows[0]["cnt"]
            total_monto += float(rows[0]["monto"])
    return total_count, total_monto
