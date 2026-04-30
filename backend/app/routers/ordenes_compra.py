from fastapi import APIRouter, Query

from ..cache import cached
from ..odc_helpers import (
    query_odc_distribucion_montos,
    query_odc_lead_time,
    query_odc_mensual,
    query_odc_ordenes_proveedor,
    query_odc_por_estado,
    query_odc_por_forma_pago,
    query_odc_por_linea,
    query_odc_por_tipo,
    query_odc_top_proveedores,
)

router = APIRouter(prefix="/ordenes-compra", tags=["Órdenes de Compra"])


@router.get("/mensual")
@cached()
async def get_mensual(
    fecha_inicio: str | None = Query(None),
    fecha_fin: str | None = Query(None),
    lineas: list[str] | None = Query(None),
    estados: list[int] | None = Query(None),
    subcentro: str | None = Query(None),
    rango_min: float | None = Query(None),
    rango_max: float | None = Query(None),
    tipo_odc: str | None = Query(None),
):
    return query_odc_mensual(tipo_odc, lineas, fecha_inicio, fecha_fin, estados, subcentro, rango_min, rango_max)


@router.get("/por_tipo")
@cached()
async def get_por_tipo(
    fecha_inicio: str | None = Query(None),
    fecha_fin: str | None = Query(None),
    lineas: list[str] | None = Query(None),
    estados: list[int] | None = Query(None),
    subcentro: str | None = Query(None),
    rango_min: float | None = Query(None),
    rango_max: float | None = Query(None),
    tipo_odc: str | None = Query(None),
):
    return query_odc_por_tipo(tipo_odc, lineas, fecha_inicio, fecha_fin, estados, subcentro, rango_min, rango_max)


@router.get("/por_forma_pago")
@cached()
async def get_por_forma_pago(
    fecha_inicio: str | None = Query(None),
    fecha_fin: str | None = Query(None),
    lineas: list[str] | None = Query(None),
    estados: list[int] | None = Query(None),
    subcentro: str | None = Query(None),
    rango_min: float | None = Query(None),
    rango_max: float | None = Query(None),
    tipo_odc: str | None = Query(None),
):
    return query_odc_por_forma_pago(tipo_odc, lineas, fecha_inicio, fecha_fin, estados, subcentro, rango_min, rango_max)


@router.get("/top_proveedores")
@cached()
async def get_top_proveedores(
    fecha_inicio: str | None = Query(None),
    fecha_fin: str | None = Query(None),
    lineas: list[str] | None = Query(None),
    estados: list[int] | None = Query(None),
    subcentro: str | None = Query(None),
    rango_min: float | None = Query(None),
    rango_max: float | None = Query(None),
    top_n: int = Query(10),
    tipo_odc: str | None = Query(None),
):
    return query_odc_top_proveedores(tipo_odc, lineas, fecha_inicio, fecha_fin, estados, subcentro, rango_min, rango_max, top_n)


@router.get("/proveedores/{nit}/ordenes")
@cached()
async def get_ordenes_proveedor(
    nit: str,
    fecha_inicio: str | None = Query(None),
    fecha_fin: str | None = Query(None),
    lineas: list[str] | None = Query(None),
    estados: list[int] | None = Query(None),
    subcentro: str | None = Query(None),
    rango_min: float | None = Query(None),
    rango_max: float | None = Query(None),
    tipo_odc: str | None = Query(None),
    limit: int = Query(100),
):
    return query_odc_ordenes_proveedor(
        nit,
        tipo_odc,
        lineas,
        fecha_inicio,
        fecha_fin,
        estados,
        subcentro,
        rango_min,
        rango_max,
        limit,
    )


@router.get("/por_estado")
@cached()
async def get_por_estado(
    fecha_inicio: str | None = Query(None),
    fecha_fin: str | None = Query(None),
    lineas: list[str] | None = Query(None),
    subcentro: str | None = Query(None),
    rango_min: float | None = Query(None),
    rango_max: float | None = Query(None),
    tipo_odc: str | None = Query(None),
):
    return query_odc_por_estado(tipo_odc, lineas, fecha_inicio, fecha_fin, subcentro, rango_min, rango_max)


@router.get("/distribucion_montos")
@cached()
async def get_distribucion_montos(
    fecha_inicio: str | None = Query(None),
    fecha_fin: str | None = Query(None),
    lineas: list[str] | None = Query(None),
    estados: list[int] | None = Query(None),
    subcentro: str | None = Query(None),
    tipo_odc: str | None = Query(None),
):
    return query_odc_distribucion_montos(tipo_odc, lineas, fecha_inicio, fecha_fin, estados, subcentro)


@router.get("/lead_time")
@cached()
async def get_lead_time(
    fecha_inicio: str | None = Query(None),
    fecha_fin: str | None = Query(None),
    lineas: list[str] | None = Query(None),
    subcentro: str | None = Query(None),
    tipo_odc: str | None = Query(None),
):
    return query_odc_lead_time(tipo_odc, lineas, fecha_inicio, fecha_fin, subcentro)


@router.get("/por_linea")
@cached()
async def get_por_linea(
    fecha_inicio: str | None = Query(None),
    fecha_fin: str | None = Query(None),
    estados: list[int] | None = Query(None),
    subcentro: str | None = Query(None),
    rango_min: float | None = Query(None),
    rango_max: float | None = Query(None),
    tipo_odc: str | None = Query(None),
):
    return query_odc_por_linea(tipo_odc, fecha_inicio, fecha_fin, estados, subcentro, rango_min, rango_max)
