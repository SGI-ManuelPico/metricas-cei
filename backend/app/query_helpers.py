from .models import VALID_PREFIXES


def build_linea_filter(column: str, lineas: list[str] | None) -> tuple[str, list]:
    """Build WHERE clause fragment to filter by línea de negocio prefix."""
    if not lineas:
        placeholders = ",".join(["%s"] * len(VALID_PREFIXES))
        return f"LEFT({column}, 1) IN ({placeholders})", list(VALID_PREFIXES)
    placeholders = ",".join(["%s"] * len(lineas))
    return f"LEFT({column}, 1) IN ({placeholders})", list(lineas)


def build_date_filter(column: str, fecha_inicio: str | None, fecha_fin: str | None) -> tuple[str, list]:
    """Build WHERE clause fragment for date range."""
    clauses = []
    params = []
    if fecha_inicio:
        clauses.append(f"{column} >= %s")
        params.append(fecha_inicio)
    if fecha_fin:
        clauses.append(f"{column} <= %s")
        params.append(fecha_fin)
    return " AND ".join(clauses) if clauses else "", params


def build_estado_filter(column: str, estados: list[int] | None) -> tuple[str, list]:
    """Build WHERE clause fragment for estado filter."""
    if not estados:
        return "", []
    placeholders = ",".join(["%s"] * len(estados))
    return f"{column} IN ({placeholders})", list(estados)


def build_subcentro_filter(column: str, subcentro: str | None) -> tuple[str, list]:
    """Build WHERE clause fragment for specific subcentro."""
    if not subcentro:
        return "", []
    return f"{column} = %s", [subcentro]


def build_where(fragments: list[tuple[str, list]]) -> tuple[str, list]:
    """Combine WHERE clause fragments into a single WHERE clause."""
    clauses = []
    params = []
    for clause, p in fragments:
        if clause:
            clauses.append(clause)
            params.extend(p)
    if not clauses:
        return "", params
    return "WHERE " + " AND ".join(clauses), params
