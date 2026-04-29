from fastapi import APIRouter, Query

from ..cache import cached
from ..database import fetch_all
from ..models import ESTADO_SOLICITUD, LINEA_NEGOCIO_MAP, VALID_PREFIXES
from ..query_helpers import (
    build_date_filter,
    build_estado_filter,
    build_linea_filter,
    build_subcentro_filter,
    build_where,
)

router = APIRouter(prefix="/solicitudes", tags=["Solicitudes"])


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
        f"COUNT(*) as cantidad FROM solicitud {where} GROUP BY mes ORDER BY mes",
        tuple(params),
    )
    return [{"mes": r["mes"], "cantidad": r["cantidad"]} for r in rows]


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
        f"SELECT COALESCE(tipoSolicitud, 'Sin tipo') as tipo, COUNT(*) as cantidad "
        f"FROM solicitud {where} GROUP BY tipo ORDER BY cantidad DESC",
        tuple(params),
    )
    return [{"tipo": r["tipo"], "cantidad": r["cantidad"]} for r in rows]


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
        f"FROM solicitud {where} GROUP BY estado ORDER BY cantidad DESC",
        tuple(params),
    )
    return [
        {"estado": ESTADO_SOLICITUD.get(r["estado"], str(r["estado"])), "cantidad": r["cantidad"]}
        for r in rows
    ]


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
        f"FROM solicitud {where} GROUP BY mes, idEstado ORDER BY mes",
        tuple(params),
    )
    monthly: dict[str, dict] = {}
    for r in rows:
        mes = r["mes"]
        if mes not in monthly:
            monthly[mes] = {"mes": mes, "total": 0, "aprobadas": 0, "rechazadas": 0}
        monthly[mes]["total"] += r["cantidad"]
        if r["idEstado"] == 3:
            monthly[mes]["aprobadas"] += r["cantidad"]
        elif r["idEstado"] in (4, 5):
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


@router.get("/por_linea")
@cached()
async def get_por_linea(
    fecha_inicio: str | None = Query(None),
    fecha_fin: str | None = Query(None),
    estados: list[int] | None = Query(None),
    subcentro: str | None = Query(None),
):
    frags = [
        build_linea_filter("codigoSubcentroCostos", None),
        build_date_filter("fechaCreacion", fecha_inicio, fecha_fin),
        build_estado_filter("idEstado", estados),
        build_subcentro_filter("codigoSubcentroCostos", subcentro),
    ]
    where, params = build_where(frags)
    rows = fetch_all(
        f"SELECT LEFT(codigoSubcentroCostos, 1) as prefijo, COUNT(*) as cantidad "
        f"FROM solicitud {where} GROUP BY prefijo ORDER BY cantidad DESC",
        tuple(params),
    )
    return [
        {"linea": LINEA_NEGOCIO_MAP.get(r["prefijo"], r["prefijo"]), "cantidad": r["cantidad"]}
        for r in rows if r["prefijo"] in VALID_PREFIXES
    ]
