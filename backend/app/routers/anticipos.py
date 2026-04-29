from fastapi import APIRouter, Query

from ..cache import cached
from ..database import fetch_all
from ..models import LINEA_NEGOCIO_MAP, RANGOS_PRECIO, VALID_PREFIXES
from ..query_helpers import (
    build_date_filter,
    build_linea_filter,
    build_subcentro_filter,
    build_where,
)

router = APIRouter(prefix="/anticipos", tags=["Anticipos"])


def _base_frags(lineas, fecha_inicio, fecha_fin, subcentro, estado=None):
    frags = [
        build_linea_filter("codigoCentroCostos", lineas),
        build_date_filter("fecha", fecha_inicio, fecha_fin),
        build_subcentro_filter("codigoCentroCostos", subcentro),
    ]
    if estado:
        frags.append(("estado = %s", [estado]))
    return frags


@router.get("/mensual")
@cached()
async def get_mensual(
    fecha_inicio: str | None = Query(None),
    fecha_fin: str | None = Query(None),
    lineas: list[str] | None = Query(None),
    subcentro: str | None = Query(None),
    estado: str | None = Query(None),
):
    frags = _base_frags(lineas, fecha_inicio, fecha_fin, subcentro, estado)
    where, params = build_where(frags)
    rows = fetch_all(
        f"SELECT CONCAT(YEAR(fecha), '-', LPAD(MONTH(fecha), 2, '0')) as mes, "
        f"COUNT(*) as cantidad, COALESCE(SUM(valor), 0) as monto "
        f"FROM anticipo {where} GROUP BY mes ORDER BY mes",
        tuple(params),
    )
    return [{"mes": r["mes"], "cantidad": r["cantidad"], "monto": float(r["monto"])} for r in rows]


@router.get("/por_estado")
@cached()
async def get_por_estado(
    fecha_inicio: str | None = Query(None),
    fecha_fin: str | None = Query(None),
    lineas: list[str] | None = Query(None),
    subcentro: str | None = Query(None),
):
    frags = [
        build_linea_filter("codigoCentroCostos", lineas),
        build_date_filter("fecha", fecha_inicio, fecha_fin),
        build_subcentro_filter("codigoCentroCostos", subcentro),
    ]
    where, params = build_where(frags)
    rows = fetch_all(
        f"SELECT COALESCE(estado, 'Sin estado') as estado, COUNT(*) as cantidad, "
        f"COALESCE(SUM(valor), 0) as monto "
        f"FROM anticipo {where} GROUP BY estado ORDER BY cantidad DESC",
        tuple(params),
    )
    return [{"estado": r["estado"], "cantidad": r["cantidad"], "monto": float(r["monto"])} for r in rows]


@router.get("/top_destinos")
@cached()
async def get_top_destinos(
    fecha_inicio: str | None = Query(None),
    fecha_fin: str | None = Query(None),
    lineas: list[str] | None = Query(None),
    subcentro: str | None = Query(None),
    estado: str | None = Query(None),
    top_n: int = Query(10),
):
    frags = _base_frags(lineas, fecha_inicio, fecha_fin, subcentro, estado)
    where, params = build_where(frags)
    rows = fetch_all(
        f"SELECT COALESCE(destino, 'Sin destino') as destino, COUNT(*) as cantidad, "
        f"COALESCE(SUM(valor), 0) as monto "
        f"FROM anticipo {where} GROUP BY destino ORDER BY cantidad DESC LIMIT %s",
        tuple(params + [top_n]),
    )
    return [{"destino": r["destino"], "cantidad": r["cantidad"], "monto": float(r["monto"])} for r in rows]


@router.get("/por_linea")
@cached()
async def get_por_linea(
    fecha_inicio: str | None = Query(None),
    fecha_fin: str | None = Query(None),
    subcentro: str | None = Query(None),
    estado: str | None = Query(None),
):
    frags = [
        build_linea_filter("codigoCentroCostos", None),
        build_date_filter("fecha", fecha_inicio, fecha_fin),
        build_subcentro_filter("codigoCentroCostos", subcentro),
    ]
    if estado:
        frags.append(("estado = %s", [estado]))
    where, params = build_where(frags)
    rows = fetch_all(
        f"SELECT LEFT(codigoCentroCostos, 1) as prefijo, COUNT(*) as cantidad, "
        f"COALESCE(SUM(valor), 0) as monto "
        f"FROM anticipo {where} GROUP BY prefijo ORDER BY monto DESC",
        tuple(params),
    )
    return [
        {
            "linea": LINEA_NEGOCIO_MAP.get(r["prefijo"], r["prefijo"]),
            "cantidad": r["cantidad"],
            "monto": float(r["monto"]),
        }
        for r in rows if r["prefijo"] in VALID_PREFIXES
    ]


@router.get("/distribucion_montos")
@cached()
async def get_distribucion_montos(
    fecha_inicio: str | None = Query(None),
    fecha_fin: str | None = Query(None),
    lineas: list[str] | None = Query(None),
    subcentro: str | None = Query(None),
    estado: str | None = Query(None),
):
    result = []
    for label, lower, upper in RANGOS_PRECIO:
        frags = _base_frags(lineas, fecha_inicio, fecha_fin, subcentro, estado)
        frags.append(("valor >= %s", [lower]))
        if upper != float("inf"):
            frags.append(("valor < %s", [upper]))
        where, params = build_where(frags)
        rows = fetch_all(
            f"SELECT COUNT(*) as cantidad, COALESCE(SUM(valor), 0) as monto "
            f"FROM anticipo {where}",
            tuple(params),
        )
        result.append({
            "rango": label,
            "cantidad": rows[0]["cantidad"] if rows else 0,
            "monto": float(rows[0]["monto"]) if rows else 0,
        })
    return result
