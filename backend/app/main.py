import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routers import anticipos, filtros, ordenes_compra, overview, requisiciones, solicitudes

load_dotenv()

app = FastAPI(
    title="Estadísticas CEI",
    description="API de estadísticas de gestión de compras y anticipos",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(overview.router, prefix="/api")
app.include_router(solicitudes.router, prefix="/api")
app.include_router(requisiciones.router, prefix="/api")
app.include_router(ordenes_compra.router, prefix="/api")
app.include_router(anticipos.router, prefix="/api")
app.include_router(filtros.router, prefix="/api")


@app.get("/health")
async def health():
    return {"status": "ok"}
