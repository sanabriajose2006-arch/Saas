from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import schemas
import services

router = APIRouter(
    prefix="/simulador",
    tags=["HU-08 — Simulador de Impacto Financiero"]
)

@router.post("/", response_model=schemas.SimuladorResponse)
def simular_impacto(simulacion: schemas.SimuladorInput, db: Session = Depends(get_db)):
    if simulacion.tipo_movimiento not in ["Ingreso", "Egreso"]:
        raise HTTPException(status_code=400, detail="tipo_movimiento debe ser Ingreso o Egreso")

    if simulacion.monto_bruto <= 0:
        raise HTTPException(status_code=400, detail="El monto debe ser mayor a cero")

    resultado = services.simular_impacto(
        db=db,
        id_empresa=simulacion.id_empresa,
        tipo_movimiento=simulacion.tipo_movimiento,
        monto_bruto=simulacion.monto_bruto
    )

    return resultado