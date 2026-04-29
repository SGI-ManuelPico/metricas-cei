from fastapi import APIRouter, Query

from ..cache import cached
from ..database import fetch_all
from ..models import ESTADO_REQUISICION, LINEA_NEGOCIO_MAP, VALID_PREFIXES
from ..query_helpers import (
    build_date_filter,
    build_estado_filter,
    build_linea_filter,
    build_subcentro_filter,
    build_where,
)

router = APIRouter(prefix="/requisiciones", tags=["Requisiciones"])


def _base_frags(lineas, fecha_inicio, fecha_fin, estados, subcentro):
    return [
        build_linea_filter("codigoSubcentroCostos", lineas),
        build_date_filter("fechaCreacion", fecha_inicio, fecha_fin),
        build_estado_filter("idEstado", estados),
        build_subcentro_filter("codigoSubcentroCostos", subcentro),
    ]


@router.get("/mensual")
@cached()
async def get_mensual(
    fecha_inicio: str | None = Query(None),
    fecha_fin: str | None = Query(None),
    lineas: list[str] | None = Query(None),
    estados: list[int] | None = Query(None),
    subcentro: str | None = Query(None),
):
    frags = _base_frags(lineas, fecha_inicio, fecha_fin, estados, subcentro)
    where, params = build_where(frags)
    rows = fetch_all(
        f"SELECT CONCAT(YEAR(fechaCreacion), '-', LPAD(MONTH(fechaCreacion), 2, '0')) as mes, "
        f"COUNT(*) as cantidad FROM requisicion {where} GROUP BY mes ORDER BY mes",
        tuple(params),
    )
    return [{"mes": r["mes"], "cantidad": r["cantidad"]} for r in rows]


@router.get("/por_prioridad")
@cached()
async def get_por_prioridad(
    fecha_inicio: str | None = Query(None),
    fecha_fin: str | None = Query(None),
    lineas: list[str] | None = Query(None),
    estados: list[int] | None = Query(None),
    subcentro: str | None = Query(None),
):
    frags = _base_frags(lineas, fecha_inicio, fecha_fin, estados, subcentro)
    where, params = build_where(frags)
    rows = fetch_all(
        f"SELECT CASE WHEN prioridad = '' OR prioridad IS NULL THEN 'Sin prioridad' ELSE prioridad END as prioridad, "
        f"COUNT(*) as cantidad FROM requisicion {where} GROUP BY prioridad ORDER BY cantidad DESC",
        tuple(params),
    )
    return [{"prioridad": r["prioridad"], "cantidad": r["cantidad"]} for r in rows]


@router.get("/por_estado")
@cached()
async def get_por_estado(
    fecha_inicio: str | None = Query(None),
    fecha_fin: str | None = Query(None),
    lineas: list[str] | None = Query(None),
    subcentro: str | None = Query(None),
):
    frags = [
        build_linea_filter("codigoSubcentroCostos", lineas),
        build_date_filter("fechaCreacion", fecha_inicio, fecha_fin),
        build_subcentro_filter("codigoSubcentroCostos", subcentro),
    ]
    where, params = build_where(frags)
    rows = fetch_all(
        f"SELECT idEstado as estado, COUNT(*) as cantidad "
        f"FROM requisicion {where} GROUP BY estado ORDER BY cantidad DESC",
        tuple(params),
    )
    return [
        {"estado": ESTADO_REQUISICION.get(r["estado"], str(r["estado"])), "cantidad": r["cantidad"]}
        for r in rows
    ]


@router.get("/por_tipo")
@cached()
async def get_por_tipo(
    fecha_inicio: str | None = Query(None),
    fecha_fin: str | None = Query(None),
    lineas: list[str] | None = Query(None),
    estados: list[int] | None = Query(None),
    subcentro: str | None = Query(None),
):
    frags = _base_frags(lineas, fecha_inicio, fecha_fin, estados, subcentro)
    where, params = build_where(frags)
    rows = fetch_all(
        f"SELECT CASE WHEN tipoSolicitud IS NULL OR tipoSolicitud = '0' THEN 'Sin tipo' "
        f"ELSE tipoSolicitud END as tipo, COUNT(*) as cantidad "
        f"FROM requisicion {where} GROUP BY tipo ORDER BY cantidad DESC",
        tuple(params),
    )
    return [{"tipo": r["tipo"], "cantidad": r["cantidad"]} for r in rows]


@router.get("/tasa_aprobacion")
@cached()
async def get_tasa_aprobacion(
    fecha_inicio: str | None = Query(None),
    fecha_fin: str | None = Query(None),
    lineas: list[str] | None = Query(None),
    subcentro: str | None = Query(None),
):
    frags = [
        build_linea_filter("codigoSubcentroCostos", lineas),
        build_date_filter("fechaCreacion", fecha_inicio, fecha_fin),
        build_subcentro_filter("codigoSubcentroCostos", subcentro),
    ]
    where, params = build_where(frags)
    rows = fetch_all(
        f"SELECT CONCAT(YEAR(fechaCreacion), '-', LPAD(MONTH(fechaCreacion), 2, '0')) as mes, "
        f"idEstado, COUNT(*) as cantidad "
        f"FROM requisicion {where} GROUP BY mes, idEstado ORDER BY mes",
        tuple(params),
    )
    aprobados = {9}
    rechazados = {6, 11, 12, 16}

    monthly: dict[str, dict] = {}
    for r in rows:
        mes = r["mes"]
        if mes not in monthly:
            monthly[mes] = {"mes": mes, "total": 0, "aprobadas": 0, "rechazadas": 0}
        monthly[mes]["total"] += r["cantidad"]
        if r["idEstado"] in aprobados:
            monthly[mes]["aprobadas"] += r["cantidad"]
        elif r["idEstado"] in rechazados:
            monthly[mes]["rechazadas"] += r["cantidad"]

    result = []
    for m in sorted(monthly.values(), key=lambda x: x["mes"]):
        total = m["total"]
        result.append({
            "mes": m["mes"],
            "total": total,
            "aprobadas": m["aprobadas"],
            "rechazadas": m["rechazadas"],
            "pct_aprobacion": round(m["aprobadas"] / total * 100, 1) if total else 0,
            "pct_rechazo": round(m["rechazadas"] / total * 100, 1) if total else 0,
        })
    return result
