from fastapi import APIRouter, Query

from ..cache import cached
from ..database import fetch_all, fetch_one
from ..models import (
    ESTADO_ORDENCOMPRA,
    ESTADO_REQUISICION,
    ESTADO_SOLICITUD,
    LINEA_NEGOCIO_MAP,
    VALID_PREFIXES,
)
from ..odc_helpers import query_odc_por_estado, query_odc_top_proveedores, query_odc_totals
from ..query_helpers import (
    build_date_filter,
    build_linea_filter,
    build_where,
)

router = APIRouter(prefix="/overview", tags=["Overview"])


@router.get("/totales")
@cached()
async def get_totales(
    fecha_inicio: str | None = Query(None),
    fecha_fin: str | None = Query(None),
    lineas: list[str] | None = Query(None),
):
    results = {}

    for table, date_col, code_col in [
        ("solicitud", "fechaCreacion", "codigoSubcentroCostos"),
        ("requisicion", "fechaCreacion", "codigoSubcentroCostos"),
        ("anticipo", "fecha", "codigoCentroCostos"),
    ]:
        frags = [
            build_linea_filter(code_col, lineas),
            build_date_filter(date_col, fecha_inicio, fecha_fin),
        ]
        where, params = build_where(frags)
        row = fetch_one(f"SELECT COUNT(*) as total FROM {table} {where}", tuple(params))
        results[table] = row["total"] if row else 0

    odc_count, odc_monto = query_odc_totals(None, lineas, fecha_inicio, fecha_fin)
    results["ordencompra"] = odc_count
    results["ordencompra_monto"] = odc_monto

    frags = [
        build_linea_filter("codigoCentroCostos", lineas),
        build_date_filter("fecha", fecha_inicio, fecha_fin),
    ]
    where, params = build_where(frags)
    row = fetch_one(f"SELECT COALESCE(SUM(valor), 0) as monto FROM anticipo {where}", tuple(params))
    results["anticipo_monto"] = float(row["monto"]) if row else 0.0

    return results


@router.get("/tendencia_mensual")
@cached()
async def get_tendencia_mensual(
    fecha_inicio: str | None = Query(None),
    fecha_fin: str | None = Query(None),
    lineas: list[str] | None = Query(None),
):
    series = {}

    for table, date_col, code_col in [
        ("solicitud", "fechaCreacion", "codigoSubcentroCostos"),
        ("requisicion", "fechaCreacion", "codigoSubcentroCostos"),
        ("anticipo", "fecha", "codigoCentroCostos"),
    ]:
        frags = [
            build_linea_filter(code_col, lineas),
            build_date_filter(date_col, fecha_inicio, fecha_fin),
        ]
        where, params = build_where(frags)
        rows = fetch_all(
            f"SELECT CONCAT(YEAR({date_col}), '-', LPAD(MONTH({date_col}), 2, '0')) as mes, "
            f"COUNT(*) as total FROM {table} {where} GROUP BY mes ORDER BY mes",
            tuple(params),
        )
        series[table] = [{"mes": r["mes"], "total": r["total"]} for r in rows]

    # ODC: merge both tables
    from ..odc_helpers import query_odc_mensual
    odc_mensual = query_odc_mensual(None, lineas, fecha_inicio, fecha_fin)
    series["ordencompra"] = [{"mes": r["mes"], "total": r["cantidad"]} for r in odc_mensual]

    return series


@router.get("/por_linea")
@cached()
async def get_por_linea(
    fecha_inicio: str | None = Query(None),
    fecha_fin: str | None = Query(None),
    lineas: list[str] | None = Query(None),
):
    result = {}

    for table, date_col, code_col in [
        ("solicitud", "fechaCreacion", "codigoSubcentroCostos"),
        ("requisicion", "fechaCreacion", "codigoSubcentroCostos"),
        ("anticipo", "fecha", "codigoCentroCostos"),
    ]:
        frags = [
            build_linea_filter(code_col, lineas),
            build_date_filter(date_col, fecha_inicio, fecha_fin),
        ]
        where, params = build_where(frags)
        rows = fetch_all(
            f"SELECT LEFT({code_col}, 1) as prefijo, COUNT(*) as total "
            f"FROM {table} {where} GROUP BY prefijo ORDER BY total DESC",
            tuple(params),
        )
        result[table] = [
            {"linea": LINEA_NEGOCIO_MAP.get(r["prefijo"], r["prefijo"]), "total": r["total"]}
            for r in rows
            if r["prefijo"] in VALID_PREFIXES
        ]

    from ..odc_helpers import query_odc_por_linea
    odc_linea = query_odc_por_linea(None, fecha_inicio, fecha_fin)
    result["ordencompra"] = [{"linea": r["linea"], "total": r["cantidad"]} for r in odc_linea]

    return result


@router.get("/por_estado")
@cached()
async def get_por_estado(
    fecha_inicio: str | None = Query(None),
    fecha_fin: str | None = Query(None),
    lineas: list[str] | None = Query(None),
):
    result = {}

    for table, date_col, code_col, estado_col, estado_map in [
        ("solicitud", "fechaCreacion", "codigoSubcentroCostos", "idEstado", ESTADO_SOLICITUD),
        ("requisicion", "fechaCreacion", "codigoSubcentroCostos", "idEstado", ESTADO_REQUISICION),
    ]:
        frags = [
            build_linea_filter(code_col, lineas),
            build_date_filter(date_col, fecha_inicio, fecha_fin),
        ]
        where, params = build_where(frags)
        rows = fetch_all(
            f"SELECT {estado_col} as estado, COUNT(*) as total "
            f"FROM {table} {where} GROUP BY estado ORDER BY total DESC",
            tuple(params),
        )
        result[table] = [
            {"estado": estado_map.get(r["estado"], str(r["estado"])), "total": r["total"]}
            for r in rows
        ]

    odc_estado = query_odc_por_estado(None, lineas, fecha_inicio, fecha_fin)
    result["ordencompra"] = [{"estado": r["estado"], "total": r["cantidad"]} for r in odc_estado]

    frags = [
        build_linea_filter("codigoCentroCostos", lineas),
        build_date_filter("fecha", fecha_inicio, fecha_fin),
    ]
    where, params = build_where(frags)
    rows = fetch_all(
        f"SELECT estado, COUNT(*) as total FROM anticipo {where} GROUP BY estado ORDER BY total DESC",
        tuple(params),
    )
    result["anticipo"] = [{"estado": r["estado"] or "Sin estado", "total": r["total"]} for r in rows]

    return result


@router.get("/top_proveedores")
@cached()
async def get_top_proveedores(
    fecha_inicio: str | None = Query(None),
    fecha_fin: str | None = Query(None),
    lineas: list[str] | None = Query(None),
    top_n: int = Query(10),
):
    return query_odc_top_proveedores(None, lineas, fecha_inicio, fecha_fin, top_n=top_n)


@router.get("/funnel")
@cached()
async def get_funnel(
    fecha_inicio: str | None = Query(None),
    fecha_fin: str | None = Query(None),
    lineas: list[str] | None = Query(None),
):
    counts = {}
    for table, date_col, code_col in [
        ("solicitud", "fechaCreacion", "codigoSubcentroCostos"),
        ("requisicion", "fechaCreacion", "codigoSubcentroCostos"),
    ]:
        frags = [
            build_linea_filter(code_col, lineas),
            build_date_filter(date_col, fecha_inicio, fecha_fin),
        ]
        where, params = build_where(frags)
        row = fetch_one(f"SELECT COUNT(*) as total FROM {table} {where}", tuple(params))
        counts[table] = row["total"] if row else 0

    odc_count, _ = query_odc_totals(None, lineas, fecha_inicio, fecha_fin)

    return {
        "solicitudes": counts["solicitud"],
        "requisiciones": counts["requisicion"],
        "ordenes_compra": odc_count,
    }


@router.get("/concentracion_proveedores")
@cached()
async def get_concentracion_proveedores(
    fecha_inicio: str | None = Query(None),
    fecha_fin: str | None = Query(None),
    lineas: list[str] | None = Query(None),
):
    from ..models import ODC_TABLES
    merged: dict[str, float] = {}

    for cfg in ODC_TABLES.values():
        nit_col = cfg["nit_col"]
        frags = [
            build_linea_filter("codigoSubcentroCostos", lineas),
            build_date_filter("fechaCreacion", fecha_inicio, fecha_fin),
        ]
        where, params = build_where(frags)
        rows = fetch_all(
            f"SELECT {nit_col} as nit, COALESCE(SUM(subtotalSinIva), 0) as monto "
            f"FROM {cfg['table']} {where} GROUP BY {nit_col}",
            tuple(params),
        )
        for r in rows:
            nit = str(r["nit"])
            merged[nit] = merged.get(nit, 0) + float(r["monto"])

    if not merged:
        return {"hhi": 0, "top3_pct": 0, "total_proveedores": 0}

    total = sum(merged.values())
    if total == 0:
        return {"hhi": 0, "top3_pct": 0, "total_proveedores": len(merged)}

    shares = sorted([v / total for v in merged.values()], reverse=True)
    hhi = sum(s * s for s in shares) * 10000
    top3_pct = sum(shares[:3]) * 100 if len(shares) >= 3 else sum(shares) * 100

    return {
        "hhi": round(hhi, 1),
        "top3_pct": round(top3_pct, 1),
        "total_proveedores": len(merged),
    }
