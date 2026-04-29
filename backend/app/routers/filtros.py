from fastapi import APIRouter

from ..cache import cached
from ..database import fetch_all
from ..models import (
    ESTADO_ORDENCOMPRA,
    ESTADO_REQUISICION,
    ESTADO_SOLICITUD,
    LINEA_NEGOCIO_MAP,
    RANGOS_PRECIO,
    TIPO_ORDENCOMPRA,
)

router = APIRouter(prefix="/filtros", tags=["Filtros"])


@router.get("/lineas_negocio")
@cached(ttl=3600)
async def get_lineas_negocio():
    return [{"prefijo": k, "nombre": v} for k, v in LINEA_NEGOCIO_MAP.items()]


@router.get("/subcentros")
@cached(ttl=600)
async def get_subcentros(linea: str | None = None):
    if linea:
        rows = fetch_all(
            "SELECT codigo, nombre FROM subcentrocostos WHERE LEFT(codigo, 1) = %s AND estado = 1 ORDER BY nombre",
            (linea,),
        )
    else:
        rows = fetch_all(
            "SELECT codigo, nombre FROM subcentrocostos "
            "WHERE LEFT(codigo, 1) IN ('A','E','L','I','O') AND estado = 1 ORDER BY nombre"
        )
    return [{"codigo": r["codigo"], "nombre": r["nombre"]} for r in rows]


@router.get("/estados_solicitud")
@cached(ttl=3600)
async def get_estados_solicitud():
    return [{"id": k, "nombre": v} for k, v in ESTADO_SOLICITUD.items()]


@router.get("/estados_requisicion")
@cached(ttl=3600)
async def get_estados_requisicion():
    return [{"id": k, "nombre": v} for k, v in ESTADO_REQUISICION.items()]


@router.get("/estados_ordencompra")
@cached(ttl=3600)
async def get_estados_ordencompra():
    return [{"id": k, "nombre": v} for k, v in ESTADO_ORDENCOMPRA.items()]


@router.get("/tipos_ordencompra")
@cached(ttl=3600)
async def get_tipos_ordencompra():
    return [{"id": k, "nombre": v} for k, v in TIPO_ORDENCOMPRA.items()]


@router.get("/rangos_precio")
@cached(ttl=3600)
async def get_rangos_precio():
    return [
        {"label": label, "min": lower, "max": upper if upper != float("inf") else None}
        for label, lower, upper in RANGOS_PRECIO
    ]
