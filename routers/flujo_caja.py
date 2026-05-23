from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date
from database import get_db
import schemas
import services

router = APIRouter(
    prefix="/flujo-caja",
    tags=["HU-07 — Análisis de Flujo de Caja Neto"]
)

@router.get("/{id_empresa}", response_model=schemas.FlujoCajaCompleto)
def analizar_flujo_caja(
    id_empresa: int,
    fecha_desde: date,
    fecha_hasta: date,
    db: Session = Depends(get_db)
):
    resumen, movimientos = services.analizar_flujo_caja(
        db=db,
        id_empresa=id_empresa,
        fecha_desde=fecha_desde,
        fecha_hasta=fecha_hasta
    )

    if not movimientos:
        raise HTTPException(status_code=404, detail="No hay movimientos en ese período")

    return {
        "resumen": resumen,
        "movimientos": movimientos
    }