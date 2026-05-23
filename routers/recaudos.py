from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import schemas
import services

router = APIRouter(
    prefix="/recaudos",
    tags=["HU-05 — Confirmar Recaudo"]
)

@router.post("/{id_factura}", response_model=schemas.ConfirmarRecaudoResponse)
def confirmar_recaudo(id_factura: int, db: Session = Depends(get_db)):
    factura, movimiento, detalles = services.confirmar_recaudo(db, id_factura)

    if factura is None:
        raise HTTPException(status_code=404, detail="Factura no encontrada")

    if movimiento is None:
        raise HTTPException(status_code=400, detail="La factura ya fue recaudada anteriormente")

    return {
        "factura": factura,
        "movimiento": movimiento,
        "detalles_fiscales": detalles
    }