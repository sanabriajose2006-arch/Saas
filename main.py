from fastapi import FastAPI
from database import engine
import models
from routers import egresos
from routers import facturas
from routers import recaudos
from routers import flujo_caja
from routers import simulador

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SaaS Financiero para PyMEs",
    description="Sistema de gestión de liquidez y fiscalidad",
    version="1.0.0"
)

app.include_router(egresos.router)
app.include_router(facturas.router)
app.include_router(recaudos.router)
app.include_router(flujo_caja.router)
app.include_router(simulador.router)

@app.get("/")
def root():
    return {"mensaje": "SaaS Financiero corriendo correctamente"}