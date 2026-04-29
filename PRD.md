# PRD - Dashboard Estadísticas CEI

## Resumen

Dashboard interactivo para visualizar estadísticas de gestión de compras y anticipos de CEI, construido con **FastAPI** (backend API) y **Streamlit** (frontend), desplegado con **Docker Compose**.

---

## Arquitectura

| Componente | Tecnología | Rol |
|---|---|---|
| Backend API | FastAPI | Endpoints REST, caché con TTL, conexión a BD |
| Frontend | Streamlit | Dashboard interactivo, consume API REST |
| Base de datos | MySQL (AWS RDS) | Fuente de datos existente (solo lectura) |
| Gráficas | Plotly | Visualizaciones interactivas |
| Despliegue | Docker Compose | 2 contenedores: backend + frontend |
| Idioma UI | Español | Toda la interfaz en español |
| Autenticación | Ninguna | Acceso libre en red interna |

### Flujo de datos

```
MySQL (RDS) ──→ FastAPI (cache TTL) ──→ Streamlit (frontend)
                   ↑                        ↑
              Endpoints REST          Plotly charts
```

---

## Base de datos - Tablas principales

### Entidades de negocio

| Tabla | Registros | Rango fechas | Valor monetario | Campo línea negocio |
|---|---|---|---|---|
| `solicitud` | 1,226 | Oct 2024 - Abr 2026 | No directo (en `elementosolicitud`) | `codigoSubcentroCostos` |
| `requisicion` | 7,730 | Oct 2024 - Abr 2026 | No directo (en `elementorequisicion`) | `codigoSubcentroCostos` |
| `ordencompra` | 610 | Dic 2024 - Abr 2026 | Sí: `subtotalSinIva`, `totalIva`, etc. | `codigoSubcentroCostos` |
| `anticipo` | 6,168 | Ago 2024 - Abr 2026 | Sí: `valor` | `codigoCentroCostos` |

### Tablas de soporte

| Tabla | Uso |
|---|---|
| `proyecto` | 5 líneas de negocio con prefijos |
| `subcentrocostos` | Centros de costo, prefijo indica línea de negocio |
| `centrocostos` | Centro de costos padre, tiene `idProyecto` |
| `estadosolicitud` | Catálogo de estados para solicitudes |
| `estadosrequisicion` | Catálogo de estados para requisiciones |
| `estadoordencompra` | Catálogo de estados para ODC |
| `tipoordencompra` | Catálogo de tipos de orden (16 categorías) |
| `elementoordencompra` | Detalle de elementos por ODC con valores |
| `elementoanticipo` | Detalle de elementos por anticipo con valores |
| `proveedor` | Datos del proveedor (se une por `nitProveedor`) |
| `usuario` | Datos de usuarios (nombre por cédula) |

### Líneas de negocio (Proyectos)

| Prefijo | Nombre | Subcentros activos |
|---|---|---|
| A | ADMINISTRATIVO | 41 |
| E | ECOPETROL | 136 |
| L | LABORATORIO | 193 |
| I | INGENIERÍA | 55 |
| O | OTROS | 9 |

> **Nota:** Subcentros con código numérico (5xxxx, 1xx, etc.) son datos legacy y se **excluyen** del dashboard.

### Estados relevantes

**Solicitud:** Solicitado, PendienteApelacion, SolicitudAprobada, SolicitudRechazada, SolicitudRechazadaPorSistema

**Requisición:** PorAsignarResponsable, PendienteRevisión, PorModificarRequisición, PendienteAprobación, PorEvaluarViabilidad, RequisiciónRechazada, EntregadaTotalmente, EntregadaParcialmente, RequisiciónAprobada, RechazadaPorODCSupervisor, RechazadaPorODCGerente, RequisicionRechazadaPorSistema

**Orden de compra:** Creada, OdcAprobada, PorModificarOdc, PorRecibir, PendienteEntregaParcial, OdcAnulada, Cerrada, EntregadaParcial, OdcVisada

**Anticipo:** Creado, Firmado por trabajador, Revisado, Autorizado, Rechazado

---

## Páginas del Dashboard

### Filtros globales (disponibles en todas las páginas)

| Filtro | Tipo | Descripción |
|---|---|---|
| Rango de fechas | Date picker (inicio - fin) | Filtra por fecha de creación |
| Línea de negocio | Multiselect | A, E, L, I, O |
| Subcentro de costos | Select/search | Subcentro específico |
| Estado | Multiselect | Estados de la entidad actual |

### Rangos de precios (para ODC y Anticipos)

Rangos predefinidos:
- < $500,000
- $500,000 - $2,000,000
- $2,000,000 - $10,000,000
- $10,000,000 - $50,000,000
- \> $50,000,000

---

### Página 1: Overview (Resumen general)

| KPI / Gráfica | Tipo | Descripción |
|---|---|---|
| Totales por entidad | Cards/métricas | # solicitudes, # requisiciones, # ODC, # anticipos en período |
| Monto total | Cards/métricas | Suma total ODC + Anticipos en período |
| Tendencia mensual | Línea (4 series) | Volumen mensual de las 4 entidades |
| Por línea de negocio | Pie/Bar | Distribución de todas las entidades por línea |
| Por estado | Bar apilado | Distribución de estados por entidad |
| Top proveedores | Bar horizontal | Top 10 proveedores por monto en ODC |
| Funnel de conversión | Funnel chart | Solicitud → Requisición → ODC |
| Índice concentración proveedores | Indicador | Qué tan diversificados están los proveedores |

### Página 2: Solicitudes

| Gráfica | Tipo | Descripción |
|---|---|---|
| Conteo mensual | Barra/línea | Solicitudes por mes |
| Por tipo | Pie/donut | Activo vs Dotación y EPP |
| Por estado | Bar | Aprobada, Rechazada, Pendiente, etc. |
| Tasa de aprobación | Línea | % aprobación/rechazo por mes |
| Por línea de negocio | Bar | Distribución por A/E/L/I/O |

### Página 3: Requisiciones

| Gráfica | Tipo | Descripción |
|---|---|---|
| Conteo mensual | Barra/línea | Requisiciones por mes |
| Por prioridad | Pie/donut | Alta / Media / Baja |
| Por estado | Bar | Distribución de estados |
| Por tipo | Pie/donut | Activo vs Dotación y EPP |
| Tasa de aprobación | Línea | % aprobación/rechazo por mes |

### Página 4: Órdenes de Compra (ODC)

| Gráfica | Tipo | Descripción |
|---|---|---|
| Conteo y monto mensual | Doble eje (barra + línea) | # ODC + monto total por mes |
| Por tipo de orden | Bar | General, Dotación, Reactivos, etc. (16 tipos) |
| Por forma de pago | Pie/donut | Crédito, Contado, Cuotas |
| Top proveedores | Bar horizontal | Top 10 por monto |
| Por estado | Bar | PorRecibir, Cerrada, Anulada, etc. |
| Distribución de montos | Histograma | Rangos de precios predefinidos |
| Tiempo creación → aprobación | Box plot / indicador | Días promedio del ciclo |

### Página 5: Anticipos

| Gráfica | Tipo | Descripción |
|---|---|---|
| Conteo y monto mensual | Doble eje (barra + línea) | # anticipos + monto total por mes |
| Por estado | Pie/donut | Autorizado, Rechazado, Revisado, Creado |
| Top destinos | Bar horizontal | Ciudades por volumen y monto |
| Por línea de negocio | Bar | Distribución por A/E/L/I/O |
| Distribución de montos | Histograma | Rangos de precios predefinidos |

---

## Métricas adicionales (cross-entity)

| Métrica | Ubicación | Descripción |
|---|---|---|
| Funnel de conversión | Overview | Solicitud → Requisición → ODC: qué % llega a compra |
| Tiempo promedio del ciclo | Overview / ODC | Días desde solicitud hasta ODC cerrada |
| Análisis de rechazos | Overview | % rechazo por línea, por mes, tendencia |
| Concentración de proveedores | Overview / ODC | Índice Herfindahl-Hirschman o Top N % del total |

---

## Estructura del proyecto

```
estadisticas-cei/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app, CORS, startup
│   │   ├── database.py          # Conexión BD, pool
│   │   ├── models.py            # Pydantic schemas
│   │   ├── cache.py             # Cache con TTL
│   │   └── routers/
│   │       ├── overview.py      # KPIs generales
│   │       ├── solicitudes.py
│   │       ├── requisiciones.py
│   │       ├── ordenes_compra.py
│   │       └── anticipos.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── app.py                   # Streamlit main (Overview)
│   ├── api_client.py            # Cliente HTTP para consumir FastAPI
│   ├── components.py            # Componentes reutilizables (filtros, cards)
│   ├── pages/
│   │   ├── 1_Solicitudes.py
│   │   ├── 2_Requisiciones.py
│   │   ├── 3_Ordenes_Compra.py
│   │   └── 4_Anticipos.py
│   ├── requirements.txt
│   └── Dockerfile
├── docker-compose.yml
├── .env
├── PRD.md
└── pyproject.toml
```

---

## Alcance MVP (Fase 1)

- [x] PRD documentado
- [ ] Backend FastAPI: conexión BD, caché, endpoints Overview + ODC
- [ ] Frontend Streamlit: Overview + página ODC completa
- [ ] Docker Compose funcional
- [ ] Filtros globales operativos

## Fase 2

- [ ] Página Solicitudes
- [ ] Página Requisiciones
- [ ] Página Anticipos
- [ ] Métricas cross-entity (funnel, ciclo, rechazos, concentración)

---

## Decisiones técnicas

| Decisión | Elección | Alternativas descartadas |
|---|---|---|
| Arquitectura | FastAPI backend + Streamlit frontend | Streamlit directo, solo Streamlit |
| Autenticación | Ninguna | Password simple, login usuarios |
| Gráficas | Plotly | Altair, Matplotlib |
| Cache | FastAPI TTL | Streamlit cache, sin cache, ambos |
| Despliegue | Docker Compose | Local, servidor directo, cloud |
| Subcentros numéricos | Excluidos (legacy) | Categoría aparte, mapeo manual |
| Rangos de precios | Predefinidos | Slider, ambos, input manual |
| Idioma | Español | Inglés, bilingüe |
