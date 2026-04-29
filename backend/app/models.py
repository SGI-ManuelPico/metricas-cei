from pydantic import BaseModel

LINEA_NEGOCIO_MAP = {
    "A": "ADMINISTRATIVO",
    "E": "ECOPETROL",
    "L": "LABORATORIO",
    "I": "INGENIERÍA",
    "O": "OTROS",
}

VALID_PREFIXES = set(LINEA_NEGOCIO_MAP.keys())

ESTADO_SOLICITUD = {
    1: "Solicitado",
    2: "PendienteApelacion",
    3: "SolicitudAprobada",
    4: "SolicitudRechazada",
    5: "SolicitudRechazadaPorSistema",
}

ESTADO_REQUISICION = {
    1: "PorAsignarResponsable",
    2: "PendienteRevisión",
    3: "PorModificarRequisición",
    4: "PendienteAprobación",
    5: "PorEvaluarViabilidad",
    6: "RequisiciónRechazada",
    7: "EntregadaTotalmente",
    8: "EntregadaParcialmente",
    9: "RequisiciónAprobada",
    10: "PendienteAprobaciónProveedor",
    11: "RechazadaPorODCSupervisor",
    12: "RechazadaPorODCGerente",
    13: "PorAsignarMetodoEntrega",
    16: "RequisicionRechazadaPorSistema",
}

ESTADO_ORDENCOMPRA = {
    1: "Creada",
    2: "OdcAprobada",
    3: "PorModificarOdc",
    4: "PorRecibir",
    5: "PendienteEntregaParcial",
    6: "OdcAnulada",
    7: "Cerrada",
    8: "EntregadaParcial",
    9: "OdcVisada",
}

TIPO_ORDENCOMPRA = {
    1: "Dotación y EPP",
    2: "General",
    3: "Reactivos",
    4: "Mantenimiento de Vehículos",
    5: "Activos Fijos",
    6: "Consumibles",
    7: "Repuestos Equipos Laboratorio",
    8: "Herramientas",
    9: "Insumos",
    10: "Aseo y Cafetería",
    11: "Repuestos Extintores",
    12: "Equipos de Altura",
    13: "Mantenimiento de Extintores",
    16: "Adecuaciones Locativas",
}

TIPO_ORDENCOMPRA_SERVICIO = {
    1: "Materiales",
    2: "Alquiler equipos",
    3: "Honorarios",
    4: "Arrendamientos",
    5: "Contribuciones y afiliaciones",
    6: "Seguros",
    7: "Servicios técnico",
    8: "Servicios generales",
    9: "Gastos legales",
    10: "Mantenimiento y reparaciones",
    11: "Adecuaciones",
    12: "Gastos de viaje",
    13: "Activos fijos",
    14: "Diversos",
    15: "Servicio de transporte",
    16: "Alquiler de vehículo",
    17: "Subcontratados",
    18: "Servicio logístico cargue/descargue",
    19: "Servicio logístico cargue/descargue",
    20: "Servicio de Licencias",
    21: "Servicio de combustible",
    22: "Arrendamientos",
    23: "Aseo y cafetería",
    24: "Capacitaciones HSEQ",
    25: "CPS",
    26: "Transporte de personal",
    27: "Servicios varios",
    28: "Exámenes médicos ocupacionales",
    29: "GPS-vehículos",
    30: "Mantenimiento de Vehículos",
    31: "Transporte Neveras y Equipos",
    32: "Recolección Residuos Peligrosos",
    33: "Revisión y Diagnóstico Equipos",
    34: "Verificación de Equipos",
    35: "Servicio de Software",
    36: "Servicio de Software",
    37: "Servicio de Software - Sampler",
    38: "Servicio de Software",
    39: "Mantenimiento y Calificación Equipos",
    40: "Mantenimiento y Recarga Extintores",
    41: "Servicio Lavado de Vehículos",
    42: "Servicio Lavado de Tanques",
    43: "Mantenimiento preventivo Equipos Lab",
    44: "Servicio Calibración Equipos",
    45: "Prueba Interlaboratorio",
}

ODC_TABLES = {
    "producto": {
        "table": "ordencompra",
        "nit_col": "nitProveedor",
        "tipo_map": TIPO_ORDENCOMPRA,
    },
    "servicio": {
        "table": "ordencompraservicio",
        "nit_col": "nit",
        "tipo_map": TIPO_ORDENCOMPRA_SERVICIO,
    },
}

RANGOS_PRECIO = [
    ("< $500K", 0, 500_000),
    ("$500K - $2M", 500_000, 2_000_000),
    ("$2M - $10M", 2_000_000, 10_000_000),
    ("$10M - $50M", 10_000_000, 50_000_000),
    ("> $50M", 50_000_000, float("inf")),
]


class FiltrosGlobales(BaseModel):
    fecha_inicio: str | None = None
    fecha_fin: str | None = None
    lineas_negocio: list[str] | None = None
    subcentro: str | None = None
    estados: list[int] | None = None
    rango_precio_min: float | None = None
    rango_precio_max: float | None = None
